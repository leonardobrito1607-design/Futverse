package com.futverse.app.presentation

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

/** Semantic visual tokens. Screens should use these instead of inventing local palettes. */
object FutverseDesign {
    val background = Color(0xFF07120C)
    val backgroundElevated = Color(0xFF0B1A12)
    val surface = Color(0xFF10251B)
    val surfaceRaised = Color(0xFF173323)
    val surfaceHighlight = Color(0xFF1D3D2A)
    val border = Color(0xFF31563A)
    val borderSubtle = Color(0xFF233D2C)
    val accent = Color(0xFFC8F36A)
    val accentSecondary = Color(0xFF63D58A)
    val textPrimary = Color(0xFFF1F8F1)
    val textSecondary = Color(0xFFB2C5B6)
    val textMuted = Color(0xFF829889)
    val positive = Color(0xFF63D58A)
    val warning = Color(0xFFFFC857)
    val negative = Color(0xFFFF746D)
    val info = Color(0xFF78B7FF)
    val disabled = Color(0xFF526457)

    val pageHorizontal = 28.dp
    val pageVertical = 20.dp
    val sectionGap = 18.dp
    val componentGap = 10.dp
    val panelRadius = 16.dp
    val controlRadius = 12.dp
    val compactRadius = 9.dp
    val touchTargetMin = 48.dp
    val pageTitleSize = 26.sp
    val sectionTitleSize = 16.sp
    val bodySize = 13.sp
    val metadataSize = 10.sp
    val numericSize = 22.sp
}

@Composable
fun FutversePageSurface(
    modifier: Modifier = Modifier,
    contentPadding: PaddingValues = PaddingValues(
        horizontal = FutverseDesign.pageHorizontal,
        vertical = FutverseDesign.pageVertical
    ),
    content: @Composable ColumnScope.() -> Unit
) {
    Column(
        modifier.fillMaxSize().background(
            Brush.verticalGradient(
                listOf(
                    Color(0xFF10291B),
                    FutverseDesign.background,
                    Color(0xFF050B07)
                )
            )
        ).padding(contentPadding),
        content = content
    )
}

@Composable
fun FutverseSectionHeading(
    title: String,
    subtitle: String? = null,
    modifier: Modifier = Modifier,
    trailing: (@Composable RowScope.() -> Unit)? = null
) {
    Row(
        modifier.fillMaxWidth(),
        verticalAlignment = Alignment.CenterVertically
    ) {
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(
                title,
                color = FutverseDesign.textPrimary,
                fontSize = FutverseDesign.sectionTitleSize,
                fontWeight = FontWeight.Bold,
                maxLines = 1,
                overflow = TextOverflow.Ellipsis
            )
            if (!subtitle.isNullOrBlank()) {
                Text(
                    subtitle,
                    color = FutverseDesign.textSecondary,
                    fontSize = FutverseDesign.metadataSize,
                    maxLines = 2,
                    overflow = TextOverflow.Ellipsis
                )
            }
        }
        if (trailing != null) Row(content = trailing)
    }
}

@Composable
fun FutversePanel(
    modifier: Modifier = Modifier,
    padding: Dp = 16.dp,
    content: @Composable ColumnScope.() -> Unit
) {
    Card(
        modifier.fillMaxWidth().border(
            1.dp,
            FutverseDesign.borderSubtle,
            RoundedCornerShape(FutverseDesign.panelRadius)
        ),
        shape = RoundedCornerShape(FutverseDesign.panelRadius),
        colors = CardDefaults.cardColors(containerColor = FutverseDesign.surface)
    ) {
        Column(
            Modifier.fillMaxWidth().padding(padding),
            verticalArrangement = Arrangement.spacedBy(FutverseDesign.componentGap),
            content = content
        )
    }
}

@Composable
fun FutverseStatusTag(
    label: String,
    color: Color = FutverseDesign.accent,
    modifier: Modifier = Modifier
) {
    Box(
        modifier.background(color.copy(alpha = 0.12f), RoundedCornerShape(FutverseDesign.compactRadius))
            .border(1.dp, color.copy(alpha = 0.42f), RoundedCornerShape(FutverseDesign.compactRadius))
            .padding(horizontal = 9.dp, vertical = 5.dp)
    ) {
        Text(
            label.uppercase(),
            color = color,
            fontSize = 9.sp,
            fontWeight = FontWeight.ExtraBold,
            letterSpacing = 0.7.sp,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
    }
}

@Composable
fun FutverseMetric(
    label: String,
    value: String,
    modifier: Modifier = Modifier,
    valueColor: Color = FutverseDesign.textPrimary
) {
    Column(
        modifier.background(
            FutverseDesign.backgroundElevated,
            RoundedCornerShape(FutverseDesign.controlRadius)
        ).border(
            1.dp,
            FutverseDesign.borderSubtle,
            RoundedCornerShape(FutverseDesign.controlRadius)
        ).padding(horizontal = 12.dp, vertical = 10.dp),
        verticalArrangement = Arrangement.spacedBy(4.dp)
    ) {
        Text(
            value,
            color = valueColor,
            fontSize = FutverseDesign.numericSize,
            fontWeight = FontWeight.Black,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
        Text(
            label.uppercase(),
            color = FutverseDesign.textMuted,
            fontSize = FutverseDesign.metadataSize,
            fontWeight = FontWeight.Bold,
            letterSpacing = 0.7.sp,
            maxLines = 1,
            overflow = TextOverflow.Ellipsis
        )
    }
}

@Composable
fun FutversePrimaryButton(
    label: String,
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    enabled: Boolean = true
) {
    Button(
        onClick = onClick,
        enabled = enabled,
        modifier = modifier.heightIn(min = FutverseDesign.touchTargetMin),
        shape = RoundedCornerShape(FutverseDesign.controlRadius),
        colors = ButtonDefaults.buttonColors(
            containerColor = FutverseDesign.accent,
            contentColor = FutverseDesign.background,
            disabledContainerColor = FutverseDesign.disabled,
            disabledContentColor = FutverseDesign.textSecondary
        ),
        contentPadding = PaddingValues(horizontal = 18.dp, vertical = 12.dp)
    ) {
        Text(label, fontWeight = FontWeight.ExtraBold, letterSpacing = 0.6.sp)
    }
}
