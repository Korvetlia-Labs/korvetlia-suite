Attribute VB_Name = "UOLAgent"
' ============================================================================
' KORVETLIA SUITE — Adaptador de Licenciamento UOL para Microsoft Excel
' Produto: KORVETLIA SUITE | Mecanismo: UOL (Universal Offline Licensing)
' PROPRIETARY SOFTWARE — ALL RIGHTS RESERVED. Contato: jonathandebritolabs@gmail.com
'
' Este módulo NÃO contém chave privada nem substitui a verificação criptográfica
' do UOL Agent. Ele apenas executa o agente local e exibe o resultado no painel
' LICENCA. Funciona offline. Requer o UOL Agent instalado e macros habilitadas.
' ============================================================================
Option Explicit

Private Const PRODUCT_ID As String = "korvetlia-suite"

Private Function AgentExecutable() As String
    Dim p As String
    p = Environ$("LOCALAPPDATA") & "\Korvetlia\UOL\uol-agent.exe"
    If Len(Dir$(p)) > 0 Then
        AgentExecutable = p
        Exit Function
    End If
    p = Environ$("ProgramFiles") & "\Korvetlia\UOL\uol-agent.exe"
    If Len(Dir$(p)) > 0 Then
        AgentExecutable = p
        Exit Function
    End If
    AgentExecutable = "uol-agent"
End Function

Private Sub SetLicCell(ByVal nm As String, ByVal txt As String)
    On Error Resume Next
    ThisWorkbook.Names(nm).RefersToRange.Value = txt
    On Error GoTo 0
End Sub

Private Sub ResetPainel(ByVal estado As String, ByVal valido As String, ByVal mensagem As String)
    SetLicCell "LIC_ESTADO", estado
    SetLicCell "LIC_VALIDO", valido
    SetLicCell "LIC_PRODUTO", PRODUCT_ID
    SetLicCell "LIC_ID", ""
    SetLicCell "LIC_TITULAR", ""
    SetLicCell "LIC_EMAIL", ""
    SetLicCell "LIC_VALIDADE", ""
    SetLicCell "LIC_CHAVE", ""
    SetLicCell "LIC_DISPOSITIVO", ""
    SetLicCell "LIC_MENSAGEM", mensagem
    SetLicCell "LIC_VERIFICADO_EM", Format$(Now(), "yyyy-mm-dd\Thh:nn:ss")
End Sub

' Executa: uol-agent status --product korvetlia-suite --format kv
' e grava os pares LIC_* nas células nomeadas da planilha LICENCA.
Public Sub UOL_VerificarLicenca()
    Dim sh As Object, exec As Object, cmd As String, saida As String
    Dim linhas() As String, linha As String, i As Long, pos As Long
    Dim chave As String, valor As String
    Dim wsLic As Worksheet

    On Error GoTo Falha
    Set wsLic = ThisWorkbook.Worksheets("LICENCA")
    wsLic.Unprotect

    cmd = """" & AgentExecutable() & """ status --product " & PRODUCT_ID & " --format kv"
    Set sh = CreateObject("WScript.Shell")
    Set exec = sh.Exec(cmd)
    ' Aguarda no máximo ~15 s sem travar a interface
    Do While exec.Status = 0
        DoEvents
    Loop
    saida = exec.StdOut.ReadAll()

    If Len(Trim$(saida)) = 0 Then
        ResetPainel "NÃO VERIFICADO", "NAO", "O UOL Agent não retornou dados. Verifique a instalação ou execute o diagnóstico."
        GoTo Fim
    End If

    linhas = Split(Replace(saida, vbCrLf, vbLf), vbLf)
    For i = LBound(linhas) To UBound(linhas)
        linha = Trim$(linhas(i))
        pos = InStr(1, linha, "=", vbTextCompare)
        If pos > 1 Then
            chave = Trim$(Left$(linha, pos - 1))
            valor = Trim$(Mid$(linha, pos + 1))
            Select Case UCase$(chave)
                Case "LIC_ESTADO": SetLicCell "LIC_ESTADO", valor
                Case "LIC_VALIDO": SetLicCell "LIC_VALIDO", valor
                Case "LIC_PRODUTO": SetLicCell "LIC_PRODUTO", valor
                Case "LIC_ID": SetLicCell "LIC_ID", valor
                Case "LIC_TITULAR": SetLicCell "LIC_TITULAR", valor
                Case "LIC_EMAIL": SetLicCell "LIC_EMAIL", valor
                Case "LIC_VALIDADE": SetLicCell "LIC_VALIDADE", valor
                Case "LIC_CHAVE": SetLicCell "LIC_CHAVE", valor
                Case "LIC_DISPOSITIVO": SetLicCell "LIC_DISPOSITIVO", valor
                Case "LIC_MENSAGEM": SetLicCell "LIC_MENSAGEM", valor
                Case "LIC_VERIFICADO_EM": SetLicCell "LIC_VERIFICADO_EM", valor
            End Select
        End If
    Next i

    If Len(Trim$(ThisWorkbook.Names("LIC_VERIFICADO_EM").RefersToRange.Value)) = 0 Then
        SetLicCell "LIC_VERIFICADO_EM", Format$(Now(), "yyyy-mm-dd\Thh:nn:ss")
    End If
    GoTo Fim

Falha:
    ResetPainel "ERRO", "NAO", "Não foi possível executar o UOL Agent. Verifique se o agente está instalado e se as macros estão habilitadas. Detalhe: " & Err.Description

Fim:
    On Error Resume Next
    wsLic.Protect DrawingObjects:=True, Contents:=True, Scenarios:=True
    On Error GoTo 0
End Sub

' Mostra um resumo amigável do estado atual da licença.
Public Sub UOL_MostrarStatus()
    Dim ws As Worksheet
    Set ws = ThisWorkbook.Worksheets("LICENCA")
    MsgBox "Estado: " & ws.Range("C6").Value & vbCrLf & _
           "Válido neste dispositivo: " & ws.Range("C7").Value & vbCrLf & _
           "Licença: " & ws.Range("C9").Value & vbCrLf & _
           "Titular: " & ws.Range("C10").Value & vbCrLf & _
           "Mensagem: " & ws.Range("C15").Value, vbInformation, "KORVETLIA SUITE — Licença UOL"
End Sub

' Abre o painel de licença (atalho de navegação).
Public Sub UOL_AbrirPainel()
    ThisWorkbook.Worksheets("LICENCA").Activate
End Sub
