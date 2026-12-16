@echo off
REM Historical Document AI - create or check the project's isolated Windows CPU environment.
REM Usage: .\setup_environment.bat          Install missing pins and check the environment.
REM        .\setup_environment.bat --help   Print instructions only. No setup or logging.
REM No required arguments or user settings. The only optional argument is --help.
REM Install 64-bit Python 3.12 with venv and pip. First install needs package access.
REM Run again safely. Reuse a compatible .venv and never remove an incompatible one.
REM GPU diagnostics are informational. Use Colab for CUDA. Never mix Paddle builds.
REM Codes: 0 ready/help, 1 project/log access, 2 usage/Python, 3 venv creation or
REM compatibility, 4 pip install, 5 dependency, import, hardware or CPU tensor check.
setlocal EnableExtensions DisableDelayedExpansion
if not "%~2"=="" goto usage
if /i "%~1"=="--help" goto help
if not "%~1"=="" goto usage
echo ===== Historical Document AI - Windows setup =====
pushd "%~dp0" || exit /b 1
REM Internal variables only. Isolate Python imports and prevent automatic installs
REM by Windows Python launchers. All changes are local to this batch process.
set "PYTHONHOME="
set "PYTHONPATH="
set "PYTHONUTF8=1"
set "PYTHONNOUSERSITE=1"
set "PYLAUNCHER_ALLOW_INSTALL="
set "PYTHON_MANAGER_AUTOMATIC_INSTALL=false"
set "PY=.venv\Scripts\python.exe"
set "LOG=.local\setup_environment.log"
if not exist ".local\" mkdir ".local" || goto log_error
>>"%LOG%" echo ==== Setup %DATE% %TIME% ==== 
if errorlevel 1 goto log_error
echo [1/3] Checking 64-bit Python 3.12 and the project CPU environment...
if exist "%PY%" echo Reusing .venv after validation.
if not exist ".venv\" echo Creating .venv in the project folder.
echo Setup log: "%CD%\%LOG%"
call :setup >>"%LOG%" 2>&1
if errorlevel 1 goto result
echo [2/3] Checking pinned packages and installing any missing dependencies...
call :install >>"%LOG%" 2>&1
if errorlevel 1 goto result
echo [3/3] Checking imports, dependencies and a Paddle CPU tensor...
call :validate >>"%LOG%" 2>&1
:result
set "RC=%errorlevel%"
if "%RC%"=="0" (
    type ".local\hardware.txt"
    echo SUCCESS. The CPU environment is ready.
    echo Next: .\run_pipeline.bat "D:\Datasets\Historical_Books"
) else (
    echo ERROR. Setup failed with code %RC%. See "%CD%\%LOG%".
    if "%RC%"=="2" echo Install 64-bit Python 3.12 with py.exe or put Python 3.12 on PATH.
    if "%RC%"=="3" echo Check .venv. Move an incompatible environment aside and run setup again.
    if "%RC%"=="4" echo Check disk space, package access and the pip errors in the log.
    if "%RC%"=="5" echo The package or Paddle CPU checks failed. See the log for details.
)
popd
exit /b %RC%

:usage
echo ERROR. Setup takes no paths or installation options.
call :help
exit /b 2

:help
echo Historical Document AI - Windows setup
echo Usage: .\setup_environment.bat [--help]
echo Requires 64-bit Python 3.12. Creates or reuses .venv, installs pinned
echo CPU dependencies and checks Paddle. Initial downloads need internet.
echo See .local\setup_environment.log and .local\hardware.txt in the project.
echo --help prints this message without installing or writing anything.
exit /b 0

:log_error
echo ERROR. Cannot write the setup log in the project folder.
popd
exit /b 1

:setup
REM PY and LOG point inside the script folder. CHECK tests version and bitness.
REM RC propagates the result of this subroutine. Append details to the setup log.
if exist "%PY%" goto check_venv
if exist ".venv\" (
    echo Incomplete .venv. No existing files were removed.
    exit /b 3
)
set "CHECK=import sys; sys.exit(0 if sys.version_info[:2]==(3,12) and sys.maxsize>2**32 else 1)"
for %%P in ("py -3.12" "python3.12" "python") do (
    %%~P -I -c "%CHECK%"
    if not errorlevel 1 (
        echo Creating .venv using %%~P
        %%~P -I -m venv .venv
        if errorlevel 1 exit /b 3
        goto check_venv
    )
)
echo No compatible Python interpreter found.
exit /b 2

:check_venv
"%PY%" -I -c "import sys,site,pathlib; print(sys.executable, sys.version); assert sys.version_info[:2]==(3,12) and sys.maxsize>2**32; assert sys.prefix!=sys.base_prefix and pathlib.Path(sys.prefix).resolve()==pathlib.Path('.venv').resolve(); assert all(pathlib.Path(p).is_relative_to(sys.prefix) for p in site.getsitepackages()), 'System site-packages are enabled'"
if errorlevel 1 exit /b 3
"%PY%" -I -c "import importlib.metadata as m; assert not any(d.name.lower().replace('_','-')=='paddlepaddle-gpu' for d in m.distributions()), 'GPU Paddle is installed. Refusing to mix Paddle builds.'"
if errorlevel 1 exit /b 3
exit /b 0

:install
echo Checking requirements and installing missing pins locally...
"%PY%" -I -m pip --isolated --require-virtualenv --disable-pip-version-check install --no-user --retries 2 --timeout 90 paddlepaddle==3.2.2 -r requirements.txt
if errorlevel 1 exit /b 4
exit /b 0

:validate
"%PY%" -I -m pip --isolated check
if errorlevel 1 exit /b 5
"%PY%" -I -m pip --isolated list --format=freeze
if errorlevel 1 exit /b 5

REM USERPROFILE and PADDLE_PDX_CACHE_HOME keep diagnostic caches local.
REM PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK skips the optional startup network probe.
set "USERPROFILE=%CD%\.local"
set "PADDLE_PDX_CACHE_HOME=%CD%\.local\paddlex"
set "PADDLE_PDX_DISABLE_MODEL_SOURCE_CHECK=True"
"%PY%" -c "import cv2, numpy, PIL, pydantic, psutil, rapidfuzz, requests, huggingface_hub, src.cli; from src.engines import verify; from src.schema import Config; verify(Config(device='cpu')); import paddle; assert not paddle.device.is_compiled_with_cuda(); print('CPU tensor check passed.')"
if errorlevel 1 exit /b 5
"%PY%" -c "import winreg,psutil; k=winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'HARDWARE\DESCRIPTION\System\CentralProcessor\0'); print('CPU:', winreg.QueryValueEx(k,'ProcessorNameString')[0].strip(), '| logical cores:', psutil.cpu_count()); m=psutil.virtual_memory(); print(f'RAM: {m.total/2**30:.1f} GiB total, {m.available/2**30:.1f} GiB available')" >".local\hardware.txt"
if errorlevel 1 exit /b 5
>>".local\hardware.txt" echo NVIDIA GPU, driver, total VRAM, free VRAM:
nvidia-smi --query-gpu=name,driver_version,memory.total,memory.free --format=csv,noheader >>".local\hardware.txt"
if errorlevel 1 >>".local\hardware.txt" echo NVIDIA diagnostics unavailable. CPU execution remains supported.
>>".local\hardware.txt" echo GPU inference: unavailable with this CPU-only PaddlePaddle 3.2.2 installation.
type ".local\hardware.txt"
exit /b 0
