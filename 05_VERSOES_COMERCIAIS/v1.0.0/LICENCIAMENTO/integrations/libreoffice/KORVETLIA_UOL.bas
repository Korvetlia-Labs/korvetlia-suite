' ============================================================================
' KORVETLIA SUITE — Adaptador de Licenciamento UOL para LibreOffice Basic
' Produto: KORVETLIA SUITE | Mecanismo: UOL (Universal Offline Licensing)
' PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Contato: jonathandebritolabs@gmail.com
'
' Este módulo NÃO contém chave privada nem substitui a verificação criptográfica
' do UOL Agent. Executa o agente local e grava o resultado no painel LICENCA
' (células C6:C16). Funciona offline. Testado apenas por inspeção sintática;
' requer o UOL Agent instalado e macros habilitadas no LibreOffice.
' ============================================================================
Option Explicit

Const UOL_PRODUCT As String = "korvetlia-suite"

Function UOL_AgentPath() As String
    Dim s As String
    s = Environ("LOCALAPPDATA") & "\Korvetlia\UOL\uol-agent.exe"
    If FileExists(s) Then
        UOL_AgentPath = s
        Exit Function
    End If
    s = Environ("HOME") & "/.local/bin/uol-agent"
    If FileExists(s) Then
        UOL_AgentPath = s
        Exit Function
    End If
    UOL_AgentPath = "uol-agent"
End Function

Function UOL_IsWindows() As Boolean
    If InStr(1, Environ("OS"), "Windows", 1) > 0 Then
        UOL_IsWindows = True
    Else
        UOL_IsWindows = False
    End If
End Function

Sub UOL_SetCell(oSheet As Object, sCell As String, sValue As String)
    oSheet.getCellRangeByName(sCell).setString(sValue)
End Sub

Sub UOL_ResetPainel(oSheet As Object, sEstado As String, sValido As String, sMensagem As String)
    UOL_SetCell(oSheet, "C6", sEstado)
    UOL_SetCell(oSheet, "C7", sValido)
    UOL_SetCell(oSheet, "C8", UOL_PRODUCT)
    UOL_SetCell(oSheet, "C9", "")
    UOL_SetCell(oSheet, "C10", "")
    UOL_SetCell(oSheet, "C11", "")
    UOL_SetCell(oSheet, "C12", "")
    UOL_SetCell(oSheet, "C13", "")
    UOL_SetCell(oSheet, "C14", "")
    UOL_SetCell(oSheet, "C15", sMensagem)
    UOL_SetCell(oSheet, "C16", Format(Now(), "yyyy-mm-dd""T""hh:nn:ss"))
End Sub

' Executa uol-agent status --format kv e atualiza o painel LICENCA.
Sub UOL_VerificarLicenca
    Dim oDoc As Object, oSheet As Object
    Dim sAgent As String, sTmp As String, sOut As String, sScript As String
    Dim sCmd As String, iFile As Integer, sLine As String
    Dim sKey As String, sVal As String, iPos As Integer
    Dim bWindows As Boolean

    oDoc = ThisComponent
    oSheet = oDoc.Sheets.getByName("LICENCA")
    bWindows = UOL_IsWindows()
    sAgent = UOL_AgentPath()

    If bWindows Then
        sTmp = Environ("TEMP") & "\kv_uol_result.txt"
        sScript = Environ("TEMP") & "\kv_uol_status.bat"
        iFile = FreeFile
        Open sScript For Output As #iFile
        Print #iFile, "@echo off"
        Print #iFile, """" & sAgent & """ status --product " & UOL_PRODUCT & " --format kv > """ & sTmp & """ 2>&1"
        Close #iFile
        Shell("cmd.exe", 0, "/c """ & sScript & """", True)
    Else
        sTmp = "/tmp/kv_uol_result.txt"
        sScript = "/tmp/kv_uol_status.sh"
        sCmd = """" & sAgent & """ status --product " & UOL_PRODUCT & " --format kv > """ & sTmp & """ 2>&1"
        iFile = FreeFile
        Open sScript For Output As #iFile
        Print #iFile, "#!/bin/sh"
        Print #iFile, sCmd
        Close #iFile
        Shell("/bin/sh", 0, """" & sScript & """", True)
    End If

    If Not FileExists(sTmp) Then
        UOL_ResetPainel(oSheet, "NÃO VERIFICADO", "NAO", "UOL Agent não encontrado ou não executado. Instale o agente em desktop suportado (modo compatibilidade).")
        Exit Sub
    End If

    iFile = FreeFile
    Open sTmp For Input As #iFile
    Do While Not EOF(iFile)
        Line Input #iFile, sLine
        sLine = Trim(sLine)
        iPos = InStr(1, sLine, "=", 1)
        If iPos > 1 Then
            sKey = UCase(Trim(Left(sLine, iPos - 1)))
            sVal = Trim(Mid(sLine, iPos + 1))
            Select Case sKey
                Case "LIC_ESTADO": UOL_SetCell(oSheet, "C6", sVal)
                Case "LIC_VALIDO": UOL_SetCell(oSheet, "C7", sVal)
                Case "LIC_PRODUTO": UOL_SetCell(oSheet, "C8", sVal)
                Case "LIC_ID": UOL_SetCell(oSheet, "C9", sVal)
                Case "LIC_TITULAR": UOL_SetCell(oSheet, "C10", sVal)
                Case "LIC_EMAIL": UOL_SetCell(oSheet, "C11", sVal)
                Case "LIC_VALIDADE": UOL_SetCell(oSheet, "C12", sVal)
                Case "LIC_CHAVE": UOL_SetCell(oSheet, "C13", sVal)
                Case "LIC_DISPOSITIVO": UOL_SetCell(oSheet, "C14", sVal)
                Case "LIC_MENSAGEM": UOL_SetCell(oSheet, "C15", sVal)
                Case "LIC_VERIFICADO_EM": UOL_SetCell(oSheet, "C16", sVal)
            End Select
        End If
    Loop
    Close #iFile
    Kill sTmp
End Sub

Sub UOL_MostrarStatus
    Dim oSheet As Object
    oSheet = ThisComponent.Sheets.getByName("LICENCA")
    MsgBox "Estado: " & oSheet.getCellRangeByName("C6").getString() & Chr(10) & _
           "Válido: " & oSheet.getCellRangeByName("C7").getString() & Chr(10) & _
           "Licença: " & oSheet.getCellRangeByName("C9").getString() & Chr(10) & _
           "Mensagem: " & oSheet.getCellRangeByName("C15").getString(), 64, "KORVETLIA SUITE — Licença UOL"
End Sub
