#pragma once

// Closed centre lines in UE world axes. Positions are ground contacts in metres,
// time is unpaused simulation time in seconds. No world or collision dependencies.
#include <algorithm>
#include <array>
#include <charconv>
#include <cmath>
#include <cstddef>
#include <limits>
#include <string>
#include <string_view>
#include <utility>
#include <vector>

namespace CT5Route
{
inline constexpr int ApexCircuit=3;
inline constexpr int CourseCount=4;

struct Vec
{
    double x=0., y=0., z=0.;
    Vec operator+(Vec b) const { return {x+b.x,y+b.y,z+b.z}; }
    Vec operator-(Vec b) const { return {x-b.x,y-b.y,z-b.z}; }
    Vec operator*(double k) const { return {k*x,k*y,k*z}; }
    double dot(Vec b) const { return x*b.x+y*b.y+z*b.z; }
    double length() const { return std::sqrt(dot(*this)); }
    double horizontalSq() const { return x*x+y*y; }
    bool finite() const { return std::isfinite(x)&&std::isfinite(y)&&std::isfinite(z); }
    Vec unit() const { const double m=length(); return m>1e-8?(*this)*(1./m):Vec{}; }
};

struct Pose
{
    Vec position, forward;
    double metres=0.;
    bool valid=false;
    int segment=0;
};

struct Status
{
    int route=0, laps=0, checkpoint=0, checkpoints=0, segment=0, turn=0;
    double length=0., metres=0., progress=0., timer=0., best=0., last=0., gap=0., turnDistance=0.;
    bool running=false, wrongWay=false, finished=false, valid=false, onRoute=false;
    // On the circuit, delta compares elapsed times at the same directed gate
    // against the last complete lap. Sector times are individual, not cumulative.
    int sector=1, split=0, targetKmh=0;
    double delta=0., splitSeconds=0., splitAge=0., splitDelta=0.;
    bool hasDelta=false, personalBest=false;
};

class Session
{
    struct Segment { Vec dir; double start, size; };
    struct Course
    {
        std::vector<Vec> points;
        std::vector<Segment> edges;
        double length=0., halfWidth=12., deckTolerance=2.1;
        int laps=0, gates=0;
        double best=0., last=0.;
        std::vector<double> priorPass;
    };
    std::array<Course,CourseCount> courses{};
    Status info{};
    std::vector<double> lapPass;
    Vec previous{};
    double previousSpeed=0., covered=0., travel=0.;
    bool tracked=false, primed=false;

    const Course& active() const { return courses[info.route]; }
    static bool indexValid(int id) { return id>=0 && id<CourseCount; }
    static double wrap(double d,double total)
    {
        d=std::fmod(d,total);
        return d<0.?d+total:d;
    }
    static double difference(double a,double b,double total)
    {
        const double d=a-b;
        return d>total*.5?d-total:d<-total*.5?d+total:d;
    }
    static std::string_view trim(std::string_view s)
    {
        const auto i=s.find_first_not_of(" \t\r");
        return i==std::string_view::npos?std::string_view{}:s.substr(i,s.find_last_not_of(" \t\r")-i+1);
    }
    static bool number(std::string_view s,double& out)
    {
        s=trim(s);
        if(s.empty())return false;
        const auto r=std::from_chars(s.data(),s.data()+s.size(),out);
        return r.ec==std::errc{}&&r.ptr==s.data()+s.size()&&std::isfinite(out);
    }
    void clearLap()
    {
        info.running=false;info.timer=0.;info.checkpoint=0;info.progress=0.;
        info.sector=1;info.split=0;info.hasDelta=info.personalBest=false;
        info.delta=info.splitDelta=info.splitAge=info.splitSeconds=0.;
        travel=0.;covered=0.;
    }
    bool inBounds(Vec diff) const
    {
        const auto& c=active();
        return diff.horizontalSq()<=c.halfWidth*c.halfWidth&&std::abs(diff.z)<=c.deckTolerance;
    }
    void navigation()
    {
        info.turn=info.targetKmh=0;info.turnDistance=0.;
        if(!info.onRoute||info.wrongWay)return;
        const bool circuit=info.route==ApexCircuit;
        const double span=(std::min)(circuit?17.:12.,info.length*.06);
        const double horizon=(std::min)(circuit?235.:155.,info.length*.48);
        // The faster circuit needs advance cues for sweeping turns. Sample a
        // short arc beyond entry so a gentle transition does not hide the apex.
        double curvature=0.;
        for(double d=0.;d<=horizon;d+=3.)
        {
            const double s=info.metres+d;
            const Vec a=At(s).position;
            auto u=a-At(s-span).position, v=At(s+span).position-a;
            u.z=0.; v.z=0.;
            u=u.unit(); v=v.unit();
            const double cross=u.x*v.y-u.y*v.x;
            if(!info.turn&&u.dot(v)<(circuit?.991:.89)&&std::abs(cross)>(circuit?.11:.15))
            {
                info.turn=cross>0.?1:-1;
                info.turnDistance=d;
                if(!circuit)break;
            }
            if(info.turn)
            {
                if(d>info.turnDistance+48.||cross*info.turn<-.1)break;
                curvature=(std::max)(curvature,(u-v).length()/span);
            }
        }
        if(curvature>0.)
            info.targetKmh=5*std::clamp(int(3.6*std::sqrt(7.2/curvature)/5.),4,40);
    }

public:
    const Status& State() const { return info; }
    const std::vector<Vec>& Points() const { return active().points; }
    bool Has(int id) const { return indexValid(id)&&!courses[id].points.empty(); }

    int NextRoute() const
    {
        constexpr int order[CourseCount]={1,ApexCircuit,0,2};
        int next=info.route;
        for(int i=0;i<CourseCount;++i)
        {
            next=order[next];
            if(Has(next))return next;
        }
        return info.route;
    }

    // Load is transactional. Invalid CSV and zero-length seams leave the active race intact.
    // Endpoints may repeat the start. The implicit final segment is included in the odometer.
    bool Load(int id,std::vector<Vec> pts,double halfWidth=12.,double deckTolerance=2.1)
    {
        if(!indexValid(id)||pts.size()<3||pts.size()>100000||!(halfWidth>=1.&&halfWidth<=60.)||
           !(deckTolerance>=.25&&deckTolerance<=8.))return false;
        for(const auto& p:pts)if(!p.finite()||p.dot(p)>1.e16)return false;
        if((pts.back()-pts.front()).length()<.01)pts.pop_back();
        if(pts.size()<3)return false;
        Course c;
        c.points=std::move(pts); c.halfWidth=halfWidth; c.deckTolerance=deckTolerance;
        c.edges.reserve(c.points.size());
        for(std::size_t i=0;i<c.points.size();++i)
        {
            const Vec delta=c.points[(i+1)%c.points.size()]-c.points[i];
            if(delta.horizontalSq()<.0001)return false;
            const double size=delta.length();
            c.edges.push_back({delta*(1./size),c.length,size});
            c.length+=size;
        }
        if(c.length<40.)return false;
        c.gates=std::clamp(int((std::min)(512.,std::round(c.length/45.))),8,512);
        if(id==ApexCircuit)
        {
            // Align timing beams exactly with the thirds of this track.
            c.gates=3*((c.gates+1)/3);
            c.priorPass.resize(c.gates+1);
        }
        courses[id]=std::move(c);
        if(!info.valid||id==info.route)Select(id);
        return true;
    }

    bool LoadCsv(int id,std::string_view csv,double halfWidth=12.,double deckTolerance=2.1)
    {
        if(csv.starts_with("\xEF\xBB\xBF"))csv.remove_prefix(3);
        std::vector<Vec> pts;
        bool first=true;
        while(!csv.empty())
        {
            const auto nl=csv.find('\n');
            auto row=trim(csv.substr(0,nl));
            csv.remove_prefix(nl==std::string_view::npos?csv.size():nl+1);
            if(row.empty()||row.front()=='#')continue;
            if(first&&(row=="x,y,z"||row=="X,Y,Z")){ first=false;continue; }
            first=false;
            const auto a=row.find(',');
            if(a==std::string_view::npos)return false;
            const auto b=row.find(',',a+1);
            if(b==std::string_view::npos)return false;
            Vec p;
            if(!number(row.substr(0,a),p.x)||!number(row.substr(a+1,b-a-1),p.y)||
               !number(row.substr(b+1),p.z)||pts.size()>=100000)return false;
            pts.push_back(p);
        }
        return Load(id,std::move(pts),halfWidth,deckTolerance);
    }

    std::string ExportCsv(int id) const
    {
        if(!Has(id))return {};
        std::string s="x,y,z\n";
        for(const Vec p:courses[id].points)
        {
            char buf[64];
            for(double value:{p.x,p.y,p.z})
            {
                auto r=std::to_chars(buf,buf+sizeof(buf),value);
                if(r.ec!=std::errc{})return {};
                s.append(buf,r.ptr);s.push_back(',');
            }
            s.back()='\n';
        }
        return s;
    }

    bool Select(int id)
    {
        if(!Has(id))return false;
        const auto& c=courses[id];
        info={};info.valid=true;info.route=id;info.length=c.length;info.checkpoints=c.gates;
        info.laps=c.laps;info.last=c.last;info.best=c.best;
        lapPass.assign(c.priorPass.size(),0.);
        Reset(true);
        return true;
    }

    Pose At(double metres) const
    {
        const auto& c=active();
        if(!info.valid||!std::isfinite(metres))return {};
        const double s=wrap(metres,c.length);
        auto nextEdge=std::upper_bound(c.edges.begin(),c.edges.end(),s,
            [](double value,const Segment& e){return value<e.start;});
        const auto i=std::size_t(nextEdge-c.edges.begin()-1);
        const auto& e=c.edges[i];
        return {c.points[i]+e.dir*(s-e.start),e.dir,s,true,int(i)};
    }

    Pose Project(Vec position,Vec forward={},bool useHistory=true) const
    {
        if(!info.valid||!position.finite()||!forward.finite())return {};
        const auto& c=active();
        const auto facing=forward.unit();
        const bool history=useHistory&&tracked&&(position-previous).dot(position-previous)<2500.;
        double bestScore=std::numeric_limits<double>::infinity();
        Pose result{};
        for(std::size_t i=0;i<c.edges.size();++i)
        {
            const auto& e=c.edges[i];
            const Vec local=position-c.points[i];
            const double along=std::clamp(local.dot(e.dir),0.,e.size);
            const Vec offset=local-e.dir*along;
            // A different storey costs more than a turn or lost continuity.
            const double spatial=offset.horizontalSq()+9.*offset.z*offset.z;
            if(spatial>bestScore)continue;
            const double s=e.start+along;
            double score=spatial+4.*(1.-std::clamp(facing.dot(e.dir),-1.,1.));
            if(history)
            {
                const double jump=std::abs(difference(s,info.metres,c.length));
                // Do not bias normal travel toward a nearby segment endpoint.
                // Only penalise a jump to a remote branch of the line.
                const double excess=(std::max)(0.,jump-8.);
                score+=(std::min)(16.,.04*excess*excess);
            }
            if(score<bestScore)
            {
                bestScore=score;
                result={c.points[i]+e.dir*along,e.dir,s>=c.length?0.:s,true,int(i)};
            }
        }
        return result;
    }

    // Return a centreline pose. The UE adapter owns a swept clearance check,
    // chassis ride-height correction and the actual teleport. Never score a reset.
    Pose Reset(bool toStart,Vec position={},Vec forward={})
    {
        const Pose p=toStart?At(0.):Project(position,forward);
        if(!p.valid)return {};
        clearLap();tracked=false;primed=toStart||p.metres<1.;
        info.finished=info.wrongWay=false;info.onRoute=true;
        info.segment=p.segment;info.metres=p.metres;info.gap=0.;
        previous=p.position;previousSpeed=0.;
        navigation();
        return p;
    }

    // Only a human standing start uses the light clock. Waiting on green
    // counts against the first split. Rolling laps use swept timing beams.
    bool ReleaseGrid()
    {
        if(info.route!=ApexCircuit||!info.valid||!primed||info.running||info.metres>.01)return false;
        tracked=true;primed=false;info.running=true;
        return true;
    }

    // Returns true only for a newly completed lap. Pause by omitting Update calls.
    bool Update(Vec position,Vec forward,double signedSpeedMps,double dtSeconds)
    {
        info.finished=false;
        if(!info.valid||dtSeconds==0.)return false;
        if(!position.finite()||!forward.finite()||!std::isfinite(signedSpeedMps)||
           !std::isfinite(dtSeconds)||dtSeconds<0.)
        {
            clearLap();tracked=primed=false;info.onRoute=false;info.turn=0;return false;
        }

        const auto p=Project(position,forward);
        if(!p.valid){clearLap();tracked=primed=false;return false;}
        const auto prior=info;
        if(info.split)info.splitAge+=dtSeconds;
        auto& c=courses[info.route];
        const Vec motion=position-previous;
        const double moved=motion.length();
        const double step=difference(p.metres,prior.metres,c.length);
        const double facing=forward.unit().dot(p.forward);
        info.gap=(position-p.position).length();
        info.onRoute=inBounds(position-p.position);
        info.metres=p.metres;info.segment=p.segment;
        info.wrongWay=info.onRoute&&std::abs(signedSpeedMps)>.4&&
            (signedSpeedMps<0.||facing<-.18||step<-.45);
        navigation();
        const double allowed=1.+dtSeconds*(2.+(std::max)(std::abs(signedSpeedMps),previousSpeed));
        // The first post-reset contact may be displaced by a collision-safe spawn.
        // Use it only as a baseline. A swept gate requires two consecutive samples.
        const bool plausible=dtSeconds<=.5&&(!tracked||(moved<=allowed&&moved<=1.+115.*dtSeconds&&
            std::abs(step)<=1.55*moved+2.+2.*(std::min)(c.halfWidth,prior.gap+info.gap)));
        const bool adjacent=tracked&&prior.onRoute&&plausible;
        const Vec origin=previous;
        tracked=true;previous=position;previousSpeed=std::abs(signedSpeedMps);
        const bool startZone=primed&&info.onRoute&&
            (p.metres<=3.||p.metres>c.length-1.);
        if(!startZone&&!(primed&&plausible&&p.metres<6.))primed=false;
        if(!info.onRoute||info.wrongWay||!plausible)
        {
            clearLap();primed=false;return false;
        }
        const bool advancing=signedSpeedMps>.05&&facing>.05&&step>1.e-7;
        if(!info.running)
        {
            const bool wraps=adjacent&&prior.metres>p.metres&&step>0.;
            if(!advancing||(!startZone&&!wraps))return false;
            if(!inBounds((wraps?origin+motion*((c.length-prior.metres)/step):position)-c.points.front()))return false;
            primed=false;info.running=true;
            covered=p.metres;travel=p.metres;
            info.timer=wraps?dtSeconds*p.metres/step:dtSeconds;
            info.progress=covered/c.length;
            return false;
        }

        if(!adjacent){clearLap();return false;}
        const double next=covered+step;
        if(next<-.25||next<info.progress*c.length-2.5){clearLap();return false;}
        // Each directed gate is tested at the interpolated crossing point,
        // including its elevation and the previous tick's position.
        const double spacing=c.length/c.gates;
        while(next+1.e-7>=spacing*(info.checkpoint+1))
        {
            const double gate=spacing*(info.checkpoint+1);
            const Pose centre=At(gate);
            const double alpha=step>0.?std::clamp((gate-covered)/step,0.,1.):0.;
            if(!advancing||!inBounds((origin+motion*alpha)-centre.position)||
               motion.dot(centre.forward)<-1.e-6||travel+moved*alpha<.74*gate)
            {
                clearLap();return false;
            }
            const int gateId=++info.checkpoint;
            const double time=info.timer+dtSeconds*alpha;
            if(info.route==ApexCircuit)
            {
                lapPass[gateId]=time;
                info.hasDelta=c.laps>0;
                info.delta=info.hasDelta?time-c.priorPass[gateId]:0.;
                const int stride=c.gates/3;
                if(gateId%stride==0)
                {
                    info.split=gateId/stride;
                    info.splitSeconds=time-lapPass[gateId-stride];
                    info.splitDelta=info.hasDelta?info.splitSeconds-(c.priorPass[gateId]-c.priorPass[gateId-stride]):0.;
                    info.splitAge=dtSeconds*(1.-alpha);
                    info.sector=info.split%3+1;
                }
            }
            if(gateId==c.gates)
            {
                info.last=c.last=time;
                info.personalBest=c.best==0.||info.last<c.best;
                if(info.personalBest)c.best=info.last;
                if(info.route==ApexCircuit)lapPass.swap(c.priorPass);
                info.best=c.best;info.laps=++c.laps;info.finished=true;
                info.timer=dtSeconds*(1.-alpha);info.checkpoint=0;
                covered=(std::max)(0.,next-c.length);
                travel=moved*(1.-alpha);info.progress=covered/c.length;
                return true;
            }
        }
        travel+=moved;covered=next;
        info.progress=(std::max)(info.progress,covered/c.length);
        info.timer+=dtSeconds;
        return false;
    }
};
} // namespace CT5Route
