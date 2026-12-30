package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.platform.LocalUriHandler
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val InfoBg = Color(0xFF06110D)
private val InfoPanel = Color(0xFF10251B)
private val InfoText = Color(0xFFF1F8F1)
private val InfoMuted = Color(0xFF9BB1A1)
private val InfoLime = Color(0xFFC8F36A)

@Composable
fun NativeSettingsScreen(onBack: () -> Unit) {
    Column(Modifier.fillMaxSize().background(InfoBg).padding(horizontal = 42.dp, vertical = 28.dp), verticalArrangement = Arrangement.SpaceBetween) {
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text("PREFERÊNCIAS", color = InfoLime, fontSize = 10.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
                Text("Configurações", color = InfoText, fontSize = 28.sp, fontWeight = FontWeight.Black)
                Text("Informações do funcionamento desta versão Android.", color = InfoMuted, fontSize = 12.sp)
            }
            Button(onClick = onBack, colors = ButtonDefaults.buttonColors(containerColor = InfoPanel, contentColor = InfoText)) { Text("VOLTAR AO MENU") }
        }
        Column(Modifier.fillMaxWidth(), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            SettingInfoCard("Orientação da tela", "Paisagem fixa", "O aplicativo mantém a orientação horizontal durante toda a carreira.")
            SettingInfoCard("Tela imersiva", "Ativada", "As barras do sistema Android são ocultadas durante o jogo.")
            SettingInfoCard("Armazenamento", "Local neste dispositivo", "As carreiras existentes são identificadas sem alterar seus arquivos durante a leitura.")
            SettingInfoCard("Compatibilidade", "Formato legado preservado", "A migração completa dos saves só será habilitada depois dos testes de backup e validação.")
        }
        Text("FUTVERSE • CONFIGURAÇÕES", color = InfoMuted, fontSize = 10.sp, letterSpacing = 1.5.sp)
    }
}

@Composable
private fun SettingInfoCard(title: String, value: String, description: String) {
    Card(Modifier.fillMaxWidth().border(1.dp, Color(0xFF294735), RoundedCornerShape(14.dp)), colors = CardDefaults.cardColors(containerColor = InfoPanel), shape = RoundedCornerShape(14.dp)) {
        Row(Modifier.fillMaxWidth().padding(horizontal = 20.dp, vertical = 16.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Text(title, color = InfoText, fontSize = 15.sp, fontWeight = FontWeight.Bold)
                Spacer(Modifier.height(4.dp))
                Text(description, color = InfoMuted, fontSize = 11.sp)
            }
            Text(value.uppercase(), color = InfoLime, fontSize = 10.sp, fontWeight = FontWeight.ExtraBold, textAlign = TextAlign.End)
        }
    }
}

@Composable
fun NativeAboutScreen(onBack: () -> Unit) {
    val uriHandler = LocalUriHandler.current
    Box(Modifier.fillMaxSize().background(InfoBg).padding(36.dp)) {
        Column(Modifier.align(Alignment.Center).fillMaxWidth(0.78f), horizontalAlignment = Alignment.CenterHorizontally) {
            Text("FUTVERSE", color = InfoText, fontSize = 38.sp, fontWeight = FontWeight.Black, letterSpacing = 5.sp)
            Text("O UNIVERSO DO FUTEBOL", color = InfoLime, fontSize = 11.sp, fontWeight = FontWeight.Bold, letterSpacing = 2.sp)
            Spacer(Modifier.height(24.dp))
            Text("Um simulador de futebol com clubes, competições, temporadas e um mundo dinâmico que evolui a cada decisão.", color = InfoMuted, fontSize = 15.sp, textAlign = TextAlign.Center, lineHeight = 23.sp)
            Spacer(Modifier.height(18.dp))
            Text("VERSÃO 1.0 ALPHA", color = InfoLime, fontSize = 10.sp, fontWeight = FontWeight.Bold, textAlign = TextAlign.Center)
            Spacer(Modifier.height(14.dp))
            Text(
                "Créditos de escudos: football-logos.cc, TheSportsDB, Wikimedia Commons e fontes oficiais. As marcas pertencem aos respectivos clubes e competições. O Futverse é um projeto independente, sem afiliação ou endosso dessas entidades.",
                color = InfoMuted,
                fontSize = 10.sp,
                lineHeight = 15.sp,
                textAlign = TextAlign.Center
            )
            Text(
                "Fonte principal dos escudos: football-logos.cc",
                Modifier.clickable { uriHandler.openUri("https://football-logos.cc") }.padding(top = 4.dp),
                color = InfoLime,
                fontSize = 10.sp,
                fontWeight = FontWeight.Bold,
                textAlign = TextAlign.Center
            )
            Spacer(Modifier.height(22.dp))
            Button(onClick = onBack, colors = ButtonDefaults.buttonColors(containerColor = InfoLime, contentColor = InfoBg)) { Text("VOLTAR AO MENU", fontWeight = FontWeight.ExtraBold) }
        }
        Text("FUTVERSE • SOBRE", Modifier.align(Alignment.BottomCenter), color = InfoMuted, fontSize = 10.sp, letterSpacing = 1.5.sp)
    }
}
