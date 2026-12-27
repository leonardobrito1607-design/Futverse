#!/usr/bin/env python3
"""Add a wide, statistics-first league table to native competition detail screens."""
from pathlib import Path
import sys

root = Path(sys.argv[1] if len(sys.argv) > 1 else ".")
presentation = root / "android/app/src/main/java/com/futverse/app/presentation"
screen = presentation / "NativeCareerSectionScreen.kt"
source = screen.read_text(encoding="utf-8")

if "NativeCompetitionStandingsTable(visibleItems" not in source:
    anchor = '            LazyColumn(Modifier.weight(1f).fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(6.dp),contentPadding=PaddingValues(bottom=12.dp)) {'
    replacement = '''            if (data.route == "competition-detail" && visibleItems.any { it.id.startsWith("table-") }) {
                NativeCompetitionStandingsTable(visibleItems, Modifier.weight(1f).fillMaxWidth())
            } else {
                LazyColumn(Modifier.weight(1f).fillMaxWidth(),verticalArrangement=Arrangement.spacedBy(6.dp),contentPadding=PaddingValues(bottom=12.dp)) {'''
    if source.count(anchor) != 1:
        raise SystemExit("Unknown native career list anchor; refusing unsafe standings patch")
    source = source.replace(anchor, replacement)
    close_anchor = '''                }
            }
        }
    }
}
'''
    # The final list/empty-state closures are unique at the end of this generated screen.
    if not source.endswith(close_anchor):
        raise SystemExit("Unknown native career screen closing structure")
    source = source[:-len(close_anchor)] + '''                }
            }
            }
        }
    }
}
'''
    screen.write_text(source, encoding="utf-8")

table = presentation / "NativeCompetitionStandingsTable.kt"
table.write_text(r'''package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

private val StandingsNavy = Color(0xFF071522)
private val StandingsPanel = Color(0xFF102638)
private val StandingsLine = Color(0xFF254256)
private val StandingsText = Color(0xFFF2F7FA)
private val StandingsMuted = Color(0xFF9CB2C0)
private val StandingsLime = Color(0xFFC8F36A)

private data class ParsedStanding(
    val position: Int,
    val club: String,
    val played: Int,
    val wins: Int,
    val draws: Int,
    val losses: Int,
    val goalsFor: Int,
    val goalsAgainst: Int,
    val points: Int
) {
    val goalDifference: Int get() = goalsFor - goalsAgainst
}

private fun parseStanding(row: CareerSectionRowUi): ParsedStanding {
    val position = row.title.substringBefore(".").trim().toIntOrNull() ?: 0
    val club = row.title.substringAfter(". ", row.title).trim()
    val stats = Regex("\\d+").findAll(row.subtitle).mapNotNull { it.value.toIntOrNull() }.toList()
    val goals = Regex("\\d+").findAll(row.detail).mapNotNull { it.value.toIntOrNull() }.toList()
    val points = Regex("\\d+").find(row.tag)?.value?.toIntOrNull() ?: 0
    return ParsedStanding(
        position = position,
        club = club,
        played = stats.getOrElse(0) { 0 },
        wins = stats.getOrElse(1) { 0 },
        draws = stats.getOrElse(2) { 0 },
        losses = stats.getOrElse(3) { 0 },
        goalsFor = goals.getOrElse(0) { 0 },
        goalsAgainst = goals.getOrElse(1) { 0 },
        points = points
    )
}

@Composable
fun NativeCompetitionStandingsTable(rows: List<CareerSectionRowUi>, modifier: Modifier = Modifier) {
    val standings = rows.map(::parseStanding)
    Column(modifier.background(StandingsNavy, RoundedCornerShape(12.dp))) {
        Row(
            Modifier.fillMaxWidth().background(Color(0xFF102B40), RoundedCornerShape(topStart = 12.dp, topEnd = 12.dp)).padding(horizontal = 12.dp, vertical = 12.dp),
            verticalAlignment = Alignment.CenterVertically
        ) {
            Column(Modifier.weight(1f)) {
                Text("CLASSIFICAÇÃO", color = StandingsText, fontSize = 14.sp, fontWeight = FontWeight.Black, letterSpacing = 1.sp)
                Text("Tabela oficial da carreira • estatísticas acumuladas", color = StandingsMuted, fontSize = 9.sp)
            }
            Text("PONTOS", color = StandingsLime, fontSize = 9.sp, fontWeight = FontWeight.Bold)
        }
        Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 8.dp, vertical = 8.dp)) {
            Column(Modifier.width(760.dp)) {
                Row(Modifier.fillMaxWidth().background(Color(0xFF18374D), RoundedCornerShape(6.dp)).padding(vertical = 9.dp), verticalAlignment = Alignment.CenterVertically) {
                    HeaderCell("POS", 42.dp)
                    HeaderCell("CLUBE", 210.dp, Alignment.Start)
                    HeaderCell("PJ", 48.dp)
                    HeaderCell("V", 42.dp)
                    HeaderCell("E", 42.dp)
                    HeaderCell("D", 42.dp)
                    HeaderCell("GP", 54.dp)
                    HeaderCell("GC", 54.dp)
                    HeaderCell("SG", 54.dp)
                    HeaderCell("PTS", 66.dp, color = StandingsLime)
                }
                standings.forEachIndexed { index, item ->
                    Row(
                        Modifier.fillMaxWidth()
                            .padding(top = 3.dp)
                            .background(if (index % 2 == 0) StandingsPanel else Color(0xFF0C1E2C), RoundedCornerShape(6.dp))
                            .padding(vertical = 10.dp),
                        verticalAlignment = Alignment.CenterVertically
                    ) {
                        BodyCell(item.position.toString(), 42.dp, color = StandingsMuted, bold = true)
                        Row(Modifier.width(210.dp).padding(start = 5.dp), verticalAlignment = Alignment.CenterVertically) {
                            Surface(color = Color(0xFF24445A), shape = RoundedCornerShape(50), modifier = Modifier.size(25.dp)) {
                                Box(contentAlignment = Alignment.Center) {
                                    Text(item.club.take(2).uppercase(), color = StandingsText, fontSize = 8.sp, fontWeight = FontWeight.Black)
                                }
                            }
                            Spacer(Modifier.width(8.dp))
                            Text(item.club, color = StandingsText, fontSize = 11.sp, fontWeight = FontWeight.SemiBold, maxLines = 1)
                        }
                        BodyCell(item.played.toString(), 48.dp)
                        BodyCell(item.wins.toString(), 42.dp)
                        BodyCell(item.draws.toString(), 42.dp)
                        BodyCell(item.losses.toString(), 42.dp)
                        BodyCell(item.goalsFor.toString(), 54.dp)
                        BodyCell(item.goalsAgainst.toString(), 54.dp)
                        BodyCell(if (item.goalDifference > 0) "+${item.goalDifference}" else item.goalDifference.toString(), 54.dp)
                        BodyCell(item.points.toString(), 66.dp, color = StandingsLime, bold = true)
                    }
                }
            }
        }
        Text(
            "PJ Jogos • V Vitórias • E Empates • D Derrotas • GP Gols pró • GC Gols contra • SG Saldo • PTS Pontos",
            Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 8.dp),
            color = StandingsMuted,
            fontSize = 8.sp
        )
    }
}

@Composable
private fun HeaderCell(label: String, width: androidx.compose.ui.unit.Dp, alignment: Alignment.Horizontal = Alignment.CenterHorizontally, color: Color = StandingsMuted) {
    Box(Modifier.width(width), contentAlignment = Alignment.Center) {
        Text(label, color = color, fontSize = 9.sp, fontWeight = FontWeight.ExtraBold, textAlign = androidx.compose.ui.text.style.TextAlign.Center)
    }
}

@Composable
private fun BodyCell(value: String, width: androidx.compose.ui.unit.Dp, color: Color = StandingsText, bold: Boolean = false) {
    Box(Modifier.width(width), contentAlignment = Alignment.Center) {
        Text(value, color = color, fontSize = 10.sp, fontWeight = if (bold) FontWeight.Bold else FontWeight.Medium)
    }
}
''', encoding="utf-8")
print("Native competition standings table generated.")
