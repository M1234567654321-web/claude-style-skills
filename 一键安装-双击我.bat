@echo off
chcp 65001 >nul
title Claude 暖纸风 Skills 一键安装
echo.
echo ============================================
echo   Claude 暖纸风 Skills 一键安装
echo ============================================
echo.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install.ps1"
echo.
echo 安装流程结束，按任意键关闭窗口。
pause >nul
