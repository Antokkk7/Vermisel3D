@echo off
rem Lance le jeu (dossier "jeu") avec le moteur SEGMent (dossier "moteur").
setlocal
set "SEGMENT_GAME_FOLDER=%~dp0jeu"
set "SEGMENT_GAME_FILE=%~dp0jeu\Game.segment"
start "" /D "%~dp0moteur" "%~dp0moteur\SEGMent.exe" %*
