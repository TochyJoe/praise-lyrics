' Praise Lyrics: puts the "Praise Lyrics" icon on the Desktop and in the Start menu.
' Double-click it again if the project folder moves or Python is reinstalled.
Option Explicit
Dim fso, sh, root, pyw, tmp, f, line
Set fso = CreateObject("Scripting.FileSystemObject")
Set sh = CreateObject("WScript.Shell")
root = fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName))

' pythonw.exe (Python without a window), found the same way the old .bat found python
tmp = sh.ExpandEnvironmentStrings("%TEMP%") & "\praise-lyrics-pythonw.txt"
sh.Run "cmd /c where pythonw > """ & tmp & """ 2>nul", 0, True
pyw = ""
If fso.FileExists(tmp) Then
  Set f = fso.OpenTextFile(tmp, 1)
  Do While Not f.AtEndOfStream
    line = Trim(f.ReadLine)
    If pyw = "" And InStr(LCase(line), "windowsapps") = 0 And fso.FileExists(line) Then pyw = line
  Loop
  f.Close
End If
If pyw = "" Then pyw = "pythonw.exe"

Sub MakeLink(path)
  Dim l
  Set l = sh.CreateShortcut(path)
  l.TargetPath = pyw
  l.Arguments = """" & root & "\praise_lyrics.py"""
  l.WorkingDirectory = root
  l.IconLocation = root & "\assets\praise-lyrics.ico,0"
  l.Description = "Praise Lyrics: live lyrics from ProPresenter to Resolume"
  l.Save
End Sub

MakeLink sh.SpecialFolders("Desktop") & "\Praise Lyrics.lnk"
MakeLink sh.SpecialFolders("Programs") & "\Praise Lyrics.lnk"
sh.Popup "The Praise Lyrics icon is on the Desktop and in the Start menu.", 4, "Praise Lyrics", 64
