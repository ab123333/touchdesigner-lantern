#include "DrivePad.h"

#include <array>
#include <cmath>
#include <cwchar>
#include <mutex>
#include <thread>
#include <vector>

#if defined(CT5_PAD_STANDALONE)
#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <windows.h>
#else
#include "Windows/WindowsHWrapper.h"
#include "Windows/AllowWindowsPlatformTypes.h"
THIRD_PARTY_INCLUDES_START
#endif
#include <setupapi.h>
extern "C" {
#include <hidsdi.h>
}
#if !defined(CT5_PAD_STANDALONE)
THIRD_PARTY_INCLUDES_END
#include "Windows/HideWindowsPlatformTypes.h"
#endif

namespace CT5Pad
{
    using Packet = std::array<unsigned char, 64>;
    // Once R3 captures a press, releasing it before the D-pad must never
    // turn a rolling diagonal into an unintended route change or motor toggle.
    struct HatKeys
    {
        bool Toggle=false,Gain=false,Up=false,Down=false;
        HatKeys(unsigned Hat,bool R3,bool& Captured)
        {
            if(Hat>=8u){ Captured=false;return; }
            Captured=Captured||R3;
            if(Captured)
            {
                Toggle=Hat>=5u&&Hat<=7u;
                Gain=Hat>=1u&&Hat<=3u;
                return;
            }
            Up=Hat==0u;
            Down=Hat==4u;
        }
    };
    // Sensor time is 3 MHz on USB. Fuse every report, even on a slow game frame.
    // Use gravity for an absolute roll reference, never integrate yaw as steering.
    struct WheelSensor
    {
        double Degrees=0., Bias=0.;
        unsigned Clock=0;
        bool Valid=false;
        static int Signed(const Packet& B,int I)
        {
            int N=B[I]+256*B[I+1];
            return N>=32768 ? N-65536:N;
        }
        void Sample(const Packet& B)
        {
            const unsigned T=unsigned(B[28])|(unsigned(B[29])<<8)|(unsigned(B[30])<<16)|(unsigned(B[31])<<24);
            const double Dt=double(T-Clock)/3000000.;
            Clock=T;
            const double X=Signed(B,22), Y=Signed(B,24), Z=Signed(B,26);
            const double Up=std::sqrt(Y*Y+Z*Z), G=std::sqrt(X*X+Up*Up)/8192.;
            if(G<.05){Valid=false;return;}
            const bool Stable=std::fabs(G-1.)<.11;
            const double Roll=std::atan2(-X,Up)*57.295779513;
            if(!Valid||Dt>.075)
            {
                Valid=Stable;
                if(Valid){Degrees=Roll; Bias=0.;}
                return;
            }
            if(Dt<=0.||Up<450.)return;
            // Positive is right hand down. Project onto the wheel's axis
            // to support a controller held flat, upright or anywhere between.
            const double Rate=(Signed(B,18)*Z-Signed(B,20)*Y)/(16.4*Up);
            if(Stable && std::fabs(Rate)<1.4 && std::fabs(Roll-Degrees)<1.)
                Bias+=(Rate-Bias)*(1.-std::exp(-Dt*.8));
            Degrees+=(Rate-Bias)*Dt;
            if(Stable)
            {
                const double Error=Roll-Degrees;
                const double Gain=std::fabs(Error)<4.?5.:1.55;
                Degrees+=Error*(1.-std::exp(-Dt*Gain));
            }
            Degrees=Degrees>84.?84.:Degrees< -84.?-84.:Degrees;
        }
    };
    struct State
    {
        Packet Raw{};
        WheelSensor Motion;
        uint64 Stamp = 0;
        uint64 Reports = 0, Writes = 0;
    };
    struct Effects
    {
        float Left = 0, Right = 0, R2 = 0, L2 = 0, ABS = 0;
        uint64 Stamp = 0;
        bool Reverse = false;
    };

    static float Clamp(float V) { return V > 0.f ? (V < 1.f ? V : 1.f) : 0.f; }
    static float Axis(unsigned char Value, float Dead)
    {
        const float V = (static_cast<float>(Value) - 127.5f) / 127.5f;
        const float Mag = Clamp((std::fabs(V) - Dead) / (1.f - Dead));
        return V < 0.f ? -Mag : Mag;
    }

    // DualSense USB 0x21 uses ten three-bit levels plus an active-zone
    // mask. Arm zone zero before motion. A stored value of seven means 8/8.
    static void Resistance(unsigned char* P, float Load, bool IsBrake)
    {
        Load=Clamp(Load);
        if (Load < .025f) { P[0]=0x05; return; }
        constexpr unsigned Gas[]   = {7,7,7,7,8,8,8,8,8,8};
        constexpr unsigned Brake[] = {8,8,8,8,8,8,8,8,8,8};
        unsigned Active=0, Strength=0;
        for (int I=0; I<10; ++I)
        {
            Active|=1u<<I;
            const unsigned Peak=IsBrake ? Brake[I]:Gas[I];
            const unsigned Level=static_cast<unsigned>((Peak-1)*Load+.5f);
            Strength|=Level<<(3*I);
        }
        P[0]=0x21;
        P[1]=static_cast<unsigned char>(Active);
        P[2]=static_cast<unsigned char>(Active>>8);
        for (int I=0; I<4; ++I) P[I+3]=static_cast<unsigned char>(Strength>>(I*8));
    }

    static Packet Encode(Effects E,uint64 Now)
    {
        const uint64 Age=Now>=E.Stamp ? Now-E.Stamp:0;
        if (!E.Stamp || Age>225) E={};
        if (Age>72) E.Left=E.Right=0.f; // a hitch must never sustain a hit
        Packet B{};
        B[0]=0x02;
        B[1]=0x0f;
        // ABS briefly softens only the physical brake trigger. It never injects
        // motor output, including when using trigger-only feedback.
        if (E.ABS>.08f && Now%91u>=38u)
            (E.Reverse ? E.R2:E.L2)*=1.f-.30f*Clamp(E.ABS);
        B[3]=static_cast<unsigned char>(Clamp(E.Right)*173.f+.5f);
        B[4]=static_cast<unsigned char>(Clamp(E.Left)*185.f+.5f);
        Resistance(B.data()+11,E.R2,E.Reverse);
        Resistance(B.data()+22,E.L2,!E.Reverse);
        return B;
    }

    // Set the USB validity flags only for changed effects. A motor click
    // must not continually restart either trigger servo, or vice versa.
    static Packet Delta(const Packet& Next,const Packet& Last)
    {
        Packet B=Next;
        B[1]=0;
        if (Next[3]!=Last[3] || Next[4]!=Last[4]) B[1]|=0x03;
        for (int I=0; I<11; ++I)
        {
            if (Next[11+I]!=Last[11+I]) B[1]|=0x04;
            if (Next[22+I]!=Last[22+I]) B[1]|=0x08;
        }
        return B;
    }

    static HANDLE OpenPad(unsigned long& ReportSize)
    {
        GUID ClassId{};
        HidD_GetHidGuid(&ClassId);
        HDEVINFO Set = SetupDiGetClassDevsW(&ClassId, nullptr, nullptr, DIGCF_PRESENT|DIGCF_DEVICEINTERFACE);
        if (Set == INVALID_HANDLE_VALUE) return INVALID_HANDLE_VALUE;
        HANDLE Found = INVALID_HANDLE_VALUE;
        for (unsigned long I=0; ; ++I)
        {
            SP_DEVICE_INTERFACE_DATA Info{};
            Info.cbSize = sizeof(Info);
            if (!SetupDiEnumDeviceInterfaces(Set, nullptr, &ClassId, I, &Info)) break;
            unsigned long Bytes = 0;
            SetupDiGetDeviceInterfaceDetailW(Set, &Info, nullptr, 0, &Bytes, nullptr);
            if (Bytes < sizeof(SP_DEVICE_INTERFACE_DETAIL_DATA_W) || Bytes > 32768) continue;
            std::vector<unsigned char> Buf(Bytes);
            auto* Entry = reinterpret_cast<SP_DEVICE_INTERFACE_DETAIL_DATA_W*>(Buf.data());
            Entry->cbSize = sizeof(SP_DEVICE_INTERFACE_DETAIL_DATA_W);
            if (!SetupDiGetDeviceInterfaceDetailW(Set, &Info, Entry, Bytes, nullptr, nullptr)) continue;
            constexpr wchar_t Target[] = L"\\\\?\\hid#vid_054c&pid_0ce6";
            if (_wcsnicmp(Entry->DevicePath, Target, sizeof(Target)/sizeof(wchar_t)-1) != 0) continue;
            HANDLE H = CreateFileW(Entry->DevicePath, GENERIC_READ | GENERIC_WRITE,
                FILE_SHARE_READ | FILE_SHARE_WRITE, nullptr, OPEN_EXISTING, FILE_FLAG_OVERLAPPED, nullptr);
            if (H == INVALID_HANDLE_VALUE) continue;
            HIDD_ATTRIBUTES Device{};
            Device.Size = sizeof(Device);
            PHIDP_PREPARSED_DATA Data = nullptr;
            if (HidD_GetAttributes(H, &Device) && Device.VendorID==0x054C && Device.ProductID==0x0CE6 &&
                HidD_GetPreparsedData(H, &Data))
            {
                HIDP_CAPS Caps{};
                const auto Status = HidP_GetCaps(Data, &Caps);
                HidD_FreePreparsedData(Data);
                if (Status==HIDP_STATUS_SUCCESS && Caps.UsagePage==1 && Caps.Usage==5 &&
                    Caps.InputReportByteLength==64 && Caps.OutputReportByteLength>=48 && Caps.OutputReportByteLength<=64)
                {
                    Found = H;
                    ReportSize = Caps.OutputReportByteLength;
                    break;
                }
            }
            CloseHandle(H);
        }
        SetupDiDestroyDeviceInfoList(Set);
        return Found;
    }

    // Caller keeps buffers alive until cancellation is acknowledged.
    static void Cancel(HANDLE Device, OVERLAPPED& O)
    {
        unsigned long N = 0;
        CancelIoEx(Device, &O);
        GetOverlappedResult(Device, &O, &N, 1);
    }

    static bool Send(HANDLE Device, HANDLE Event, const Packet& B, unsigned long Count)
    {
        OVERLAPPED O{};
        O.hEvent = Event;
        ResetEvent(Event);
        unsigned long Written = 0;
        if (!WriteFile(Device, B.data(), Count, &Written, &O))
        {
            if (GetLastError() != ERROR_IO_PENDING) return false;
            if (WaitForSingleObject(Event, 40) != WAIT_OBJECT_0)
            {
                Cancel(Device, O);
                return false;
            }
            if (!GetOverlappedResult(Device, &O, &Written, 0)) return false;
        }
        return Written == Count;
    }
}

struct FDrivePad::FWorker
{
    std::mutex Lock;
    CT5Pad::State Current;
    CT5Pad::Effects Wanted;
    bool ClearOnConnect=true;
    HANDLE Stop = CreateEventW(nullptr, 1, 0, nullptr);
    std::thread Thread;
    FWorker() { if (Stop) Thread = std::thread(&FWorker::Run, this); }
    ~FWorker()
    {
        if (Stop) SetEvent(Stop);
        if (Thread.joinable()) Thread.join();
        if (Stop) CloseHandle(Stop);
    }

    void Run()
    {
        using namespace CT5Pad;
        HANDLE Input = CreateEventW(nullptr, 1, 0, nullptr);
        HANDLE Output = CreateEventW(nullptr, 1, 0, nullptr);
        while (Input && Output && WaitForSingleObject(Stop, 0) == WAIT_TIMEOUT)
        {
            unsigned long Length = 0;
            HANDLE Device = OpenPad(Length);
            if (Device != INVALID_HANDLE_VALUE)
            {
                ClearOnConnect=true;
                Service(Device, Length, Input, Output);
                CloseHandle(Device);
                std::lock_guard<std::mutex> Guard(Lock);
                Current.Stamp = 0;
                Current.Motion = {};
                Wanted = {};
            }
            if (WaitForSingleObject(Stop, 750) != WAIT_TIMEOUT) break;
        }
        if (Input) CloseHandle(Input);
        if (Output) CloseHandle(Output);
    }

    void Service(HANDLE Device, unsigned long Length, HANDLE Input, HANDLE Output)
    {
        using namespace CT5Pad;
        const Packet Off = Encode({}, 0);
        Packet B{}, Last = Off;
        uint64 Fresh = GetTickCount64(), Sent = 0;
        bool Pending = false, Touched = false;
        HANDLE Signals[] = {Stop, Input};
        OVERLAPPED O{};
        while (WaitForSingleObject(Stop, 0) == WAIT_TIMEOUT)
        {
            unsigned long N = 0;
            if (!Pending)
            {
                O = {};
                O.hEvent = Input;
                ResetEvent(Input);
                if (!ReadFile(Device, B.data(), static_cast<unsigned long>(B.size()), &N, &O))
                {
                    if (GetLastError() != ERROR_IO_PENDING) break;
                    Pending = true;
                }
            }
            if (Pending)
            {
                const auto R = WaitForMultipleObjects(2, Signals, 0, 5);
                if (R == WAIT_OBJECT_0 || R == WAIT_FAILED) break;
                if (R == WAIT_OBJECT_0+1)
                {
                    Pending = false;
                    if (!GetOverlappedResult(Device, &O, &N, 0)) break;
                }
            }
            const uint64 Now = GetTickCount64();
            Effects E;
            {
                std::lock_guard<std::mutex> Guard(Lock);
                if (!Pending && N == 64 && B[0] == 1)
                {
                    Fresh = Now;
                    Current.Raw = B;
                    Current.Motion.Sample(B);
                    Current.Stamp = Now;
                    ++Current.Reports;
                }
                E = Wanted;
            }
            if (Now-Fresh > 300) break;
            if (Now-Sent < 8) continue;
            // Start each connection with an explicit all-off report. Static
            // pedal curves stay latched without resending them on a timer.
            if (ClearOnConnect && (Pending || N!=64 || B[0]!=1)) continue;
            const Packet Next = ClearOnConnect || Now-Fresh>200 ? Off : Encode(E,Now);
            if (!ClearOnConnect && Next==Last) continue;
            Touched=true;
            ClearOnConnect=false;
            const Packet Message=Next==Off ? Off:Delta(Next,Last);
            if (!Send(Device, Output, Message, Length)) break;
            Last = Next;
            Sent = Now;
            std::lock_guard<std::mutex> Guard(Lock);
            ++Current.Writes;
        }
        if (Pending) Cancel(Device, O);
        if (Touched && Send(Device, Output, Off, Length))
        {
            std::lock_guard<std::mutex> Guard(Lock);
            ++Current.Writes;
        }
    }
};

FDrivePad::~FDrivePad() { Close(); }

void FDrivePad::Poll()
{
    if (!Worker) Worker = new FWorker;
    CT5Pad::State S;
    {
        std::lock_guard<std::mutex> Guard(Worker->Lock);
        S = Worker->Current;
    }
    Reports = S.Reports;
    Writes = S.Writes;
    Connected = S.Stamp && GetTickCount64()-S.Stamp <= 200;
    if (!Connected)
    {
        Feel.Reset();
        {
            std::lock_guard<std::mutex> Guard(Worker->Lock);
            Worker->Wanted={};
        }
        TriggerR=TriggerL=0;
        Steer = Look = Throttle = Brake = 0.f;
        Up = Down = false;
        ChordHeld=GyroToggle=GyroGain=Recenter=MotionReady=false;
        RollDegrees=0.;
        Cross = Circle = Square = Triangle = Options = L1 = R1 = Touch = false;
        return;
    }
    const auto& B = S.Raw;
    TriggerR=B[42];TriggerL=B[43];
    Steer = CT5Pad::Axis(B[1], .065f);
    Look = CT5Pad::Axis(B[3], .12f);
    Throttle = CT5Pad::Clamp((B[6]-2.f)/253.f);
    Brake = CT5Pad::Clamp((B[5]-2.f)/253.f);
    const unsigned Hat=B[8]&15u;
    MotionReady=S.Motion.Valid;
    RollDegrees=S.Motion.Degrees;
    const CT5Pad::HatKeys Dpad(Hat,(B[9]&128)!=0,ChordHeld);
    GyroToggle=Dpad.Toggle;
    GyroGain=Dpad.Gain;
    Recenter=(B[9]&64)!=0;
    Up=Dpad.Up;
    Down=Dpad.Down;
    Boost=Hat==2u&&!ChordHeld;
    Solo=Hat==6u&&!ChordHeld;
    Cross = (B[8]&32)!=0; Circle = (B[8]&64)!=0;
    Square = (B[8]&16)!=0; Triangle = (B[8]&128)!=0;
    Options = (B[9]&32)!=0; L1 = (B[9]&1)!=0; R1 = (B[9]&2)!=0;
    Touch = (B[10]&2)!=0;
}

void FDrivePad::Feedback(float LeftMotor, float RightMotor, float ThrottleResistance, float BrakeResistance, float ABS)
{
    Feel.Reset();
    Submit({LeftMotor,RightMotor,ThrottleResistance,BrakeResistance,ABS,false});
}

void FDrivePad::SetMotorsEnabled(bool Enabled)
{
    MotorsEnabled=Enabled;
    if (!Enabled && Worker)
    {
        std::lock_guard<std::mutex> Guard(Worker->Lock);
        Worker->Wanted.Left=Worker->Wanted.Right=0.f;
    }
}

void FDrivePad::Submit(const CT5Pad::Demand& Request)
{
    if (!Worker) return;
    using CT5Pad::Clamp;
    std::lock_guard<std::mutex> Guard(Worker->Lock);
    auto& E=Worker->Wanted;
    E={};
    if (!Connected || !Worker->Current.Stamp) return;
    if (MotorsEnabled)
    {
        E.Left=Clamp(Request.Left);
        E.Right=Clamp(Request.Right);
    }
    E.Reverse=Request.Reverse;
    E.R2=Clamp(E.Reverse ? Request.Brake:Request.Gas);
    E.L2=Clamp(E.Reverse ? Request.Gas:Request.Brake);
    E.ABS=Clamp(Request.ABS);
    E.Stamp=GetTickCount64();
}

void FDrivePad::Close()
{
    if (Worker)
    {
        if (Worker->Stop) SetEvent(Worker->Stop);
        if (Worker->Thread.joinable()) Worker->Thread.join();
        Reports = Worker->Current.Reports;
        Writes = Worker->Current.Writes;
        delete Worker;
        Worker = nullptr;
    }
    Connected = Up = Down = false;
    ChordHeld=GyroToggle=GyroGain=Recenter=MotionReady=false;
    RollDegrees=0.;
    TriggerR=TriggerL=0;
    Feel.Reset();
    Steer = Look = Throttle = Brake = 0.f;
    Cross = Circle = Square = Triangle = Options = L1 = R1 = Touch = false;
}
