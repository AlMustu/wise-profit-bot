@echo off
title WISE PROFIT - ZOMBIE KILLER
color 0C

echo.
echo  ====================================================
echo     WISE PROFIT - FORCE CLEANUP
echo     Killing stuck background processes...
echo  ====================================================
echo.

echo  [1/3] Killing API Server instances...
wmic process where "commandline like '%%api_server.py%%'" call terminate >nul 2>&1

echo  [2/3] Killing Watchdog instances...
wmic process where "commandline like '%%watchdog.py%%'" call terminate >nul 2>&1

echo  [3/3] Killing Main Bot instances...
wmic process where "commandline like '%%src.main%%'" call terminate >nul 2>&1

echo.
echo  [DONE] All bot processes should be terminated.
echo  You can now run LAUNCH_WISEPROFIT.bat safely.
pause
