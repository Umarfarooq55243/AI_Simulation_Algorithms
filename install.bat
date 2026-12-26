@echo off
cd /d %~dp0
python -m pip install -r requirements.txt
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Desktop')+'\AI Simulator.lnk');$s.TargetPath=(Get-Command pythonw).Source;$s.Arguments='main.py';$s.WorkingDirectory=(Get-Location).Path;$s.Save()"
echo Desktop shortcut "AI Simulator" created.
pause
