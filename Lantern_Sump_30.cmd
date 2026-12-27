@echo off
setlocal EnableExtensions DisableDelayedExpansion
rem Limit only the coast renderer launched by this copy of TouchDesigner.
set "LANTERN_COAST_FPS=30"
if not exist "%~dp0Lantern_Sump.toe" goto missing
for %%F in ("%~dp0Lantern_Sump.toe") do if %%~zF LSS 80000000 goto missing
if not exist "%~dp0Court\Region.npz" goto missing
for %%F in ("%~dp0Court\Region.npz") do if %%~zF LSS 100000 goto missing
start "" "%~dp0Lantern_Sump.toe"
if not errorlevel 1 exit /b 0
echo Open .toe files with TouchDesigner, then try again.
pause
exit /b 1

:missing
echo Please run git lfs pull and keep the Court folder next to Lantern_Sump.toe.
pause
exit /b 2
