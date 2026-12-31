Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\Dell\OneDrive\Desktop\faq_chatbot"
WshShell.Run "cmd.exe /c run_chatbot.bat", 0, False
