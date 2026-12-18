@echo off
pushd "%~dp0"
python -m sphinx -M %* . _build
set rc=%errorlevel%
popd
exit /b %rc%
