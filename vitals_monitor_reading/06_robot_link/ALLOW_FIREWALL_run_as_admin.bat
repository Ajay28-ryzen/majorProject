@echo off
rem One time only. Right-click this file -> "Run as administrator".
rem Lets the robot (port 5555) and phones/tablets (dashboard, port 8000) reach this laptop on PRIVATE networks.
netsh advfirewall firewall add rule name="Vitals robot link 5555" dir=in action=allow protocol=TCP localport=5555 profile=private
netsh advfirewall firewall add rule name="Vitals dashboard 8000" dir=in action=allow protocol=TCP localport=8000 profile=private
echo.
echo Done. Make sure your Wi-Fi network is set to "Private" in Windows Settings - Network.
pause
