' Apunta solo en la app del móvil cada envío de Slicer Next a la impresora (envios.py), sin ventana.
' Arranca al encender el PC (tarea «Impresora3D - envíos») y también al abrir la Biblioteca 3D.
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = carpeta
py = sh.ExpandEnvironmentStrings("%LOCALAPPDATA%") & "\Programs\Python\Python313\pythonw.exe"
If Not fso.FileExists(py) Then py = "pythonw"
sh.Run """" & py & """ """ & carpeta & "\envios.py""", 0, False
' Y la impresora en directo (solo hace algo si el «Modo LAN» está encendido en la impresora)
sh.Run """" & py & """ """ & carpeta & "\impresora_lan.py""", 0, False
' Y la app «Mi Casa» (carpeta ..\MiCasa): mira los aparatos del wifi cada 2 minutos
casa = fso.GetParentFolderName(carpeta) & "\MiCasa\casa.py"
If fso.FileExists(casa) Then sh.Run """" & py & """ """ & casa & """", 0, False
