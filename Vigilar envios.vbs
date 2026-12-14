' Apunta solo en la app del móvil cada envío de Slicer Next a la impresora (envios.py), sin ventana.
' Arranca al encender el PC (tarea «Impresora3D - envíos») y también al abrir la Biblioteca 3D.
Set fso = CreateObject("Scripting.FileSystemObject")
carpeta = fso.GetParentFolderName(WScript.ScriptFullName)
Set sh = CreateObject("WScript.Shell")
sh.CurrentDirectory = carpeta
sh.Run "pythonw """ & carpeta & "\envios.py""", 0, False
