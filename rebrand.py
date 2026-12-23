import re,pathlib
A=pathlib.Path('V2rayNG/app'); M=A/'src/main'
def sub(p,old,new,count=1):
    s=p.read_text(); s,n=re.subn(old,new,s,count=count,flags=re.S)
    assert n, f'not found in {p}: {old}'; p.write_text(s)
for p in M.glob('res/values*/strings.xml'):
    p.write_text(p.read_text().replace('v2rayNG','V2wexo'))
sub(A/'build.gradle.kts', r'applicationId = "com\.v2ray\.ang"', 'applicationId = "com.wexo.v2wexo"')
t=M/'java/com/v2ray/ang/ui/mobile/compose/Theme.kt'
pal=dict(primary='2F81F7',onPrimary='FFFFFF',primaryContainer='0D2A52',onPrimaryContainer='D6E8FF',
 secondary='3FA9FF',onSecondary='00172E',secondaryContainer='102A45',onSecondaryContainer='CFE8FF',
 background='05070A',onBackground='E6EDF7',surface='05070A',onSurface='E6EDF7',surfaceVariant='131A26',
 onSurfaceVariant='9FB0C8',outline='2B4A73',outlineVariant='172338',surfaceTint='2F81F7',
 surfaceContainerLowest='000000',surfaceContainerLow='090D13',surfaceContainer='0C1119',
 surfaceContainerHigh='111825',surfaceContainerHighest='17202F')
s=t.read_text()
i=s.index('private val DarkColor'); j=s.index('// Semantic Colors')
dark=s[i:j]
for k,v in pal.items():
    dark,n=re.subn(rf'(\n\s+{k} = Color\()0xFF\w{{6}}\)[^\n]*',rf'\g<1>0xFF{v}),',dark); assert n==1,k
light=dark.replace('val DarkColor','val LightColor')
s=s[:s.index('private val LightColor')]+light+dark+s[j:]
for name,c in [('colorFabActive','2F81F7'),('colorConfigType','3FA9FF'),('colorFabInactiveDark','1E2A3D')]:
    s,n=re.subn(rf'val {name} = Color\(0xFF\w{{6}}\)',f'val {name} = Color(0xFF{c})',s); assert n==1,name
t.write_text(s)
sub(t, r'PREF_UI_MODE_NIGHT, "0"\) \?: "0"', 'PREF_UI_MODE_NIGHT, "2") ?: "2"')
sub(t, r'PREF_DYNAMIC_COLOR, true\)', 'PREF_DYNAMIC_COLOR, false)')
sub(M/'res/values/themes.xml', '#FFFFFFFF', '#FF05070A')
sub(M/'res/values/themes.xml', '#FF1C1B1F', '#FF05070A')
(M/'res/drawable/wexo_icon.xml').write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="108dp" android:height="108dp" android:viewportWidth="108" android:viewportHeight="108">
<path android:fillColor="#05070A" android:pathData="M0,0h108v108h-108z"/>
<path android:strokeColor="#2F81F7" android:strokeWidth="9" android:strokeLineCap="round" android:strokeLineJoin="round" android:pathData="M27,38L40,72L54,48L68,72L81,38"/>
</vector>''')
sub(M/'AndroidManifest.xml', '@mipmap/ic_launcher"', '@drawable/wexo_icon"', count=0)
print('rebrand ok')

# glowing pulsing connect button
b=M/'java/com/v2ray/ang/ui/mobile/main/component/MainBottomBar.kt'
s=b.read_text()
need=['androidx.compose.animation.core.animateFloat','androidx.compose.animation.core.infiniteRepeatable',
 'androidx.compose.animation.core.rememberInfiniteTransition','androidx.compose.animation.core.RepeatMode',
 'androidx.compose.animation.core.tween','androidx.compose.ui.draw.drawBehind','androidx.compose.ui.graphics.Color']
add=''.join(f'import {n}\n' for n in need if f'import {n}\n' not in s)
s=s.replace('import ',add+'import ',1)
k=s.rindex('                FloatingActionButton(')
anim='''                val pulse = rememberInfiniteTransition(label = "glow").animateFloat(
                    initialValue = 0f, targetValue = 1f,
                    animationSpec = infiniteRepeatable(tween(1400), RepeatMode.Reverse), label = "pulse"
                )
'''
s=s[:k]+anim+s[k:]
old='                        .size(KNOB_SIZE),\n'
assert s.count(old)==1
s=s.replace(old,'''                        .drawBehind {
                            val p = pulse.value
                            val glow = Color(0xFF2F81F7)
                            val strength = if (isRunning) 1f else 0.45f
                            drawCircle(glow.copy(alpha = 0.12f * strength), size.minDimension * (0.62f + 0.14f * p))
                            drawCircle(glow.copy(alpha = 0.28f * strength), size.minDimension * (0.56f + 0.06f * p))
                        }
                        .size(KNOB_SIZE),
''')
assert 'R.drawable.ic_play_24dp' in s
s=s.replace('R.drawable.ic_play_24dp','R.drawable.wexo_power')
b.write_text(s)
(M/'res/drawable/wexo_power.xml').write_text('''<vector xmlns:android="http://schemas.android.com/apk/res/android" android:width="24dp" android:height="24dp" android:viewportWidth="24" android:viewportHeight="24">
<path android:strokeColor="#FFFFFFFF" android:strokeWidth="2.4" android:strokeLineCap="round" android:pathData="M12,3L12,12M7,6.5A8,8 0,1 0,17 6.5"/>
</vector>''')
print('glow ok')

# V2WEXO layout: subscription cards instead of the tab row, bottom navigation
ui=M/'java/com/v2ray/ang/ui/mobile/main/component'
(ui/'WexoUi.kt').write_text('''package com.v2ray.ang.ui.mobile.main.component

import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.itemsIndexed
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.v2ray.ang.dto.GroupMapItem

private val Card = Color(0xFF0E1320)
private val Line = Color(0xFF1B2740)
private val Blue = Color(0xFF38D5FF)

@Composable
fun WexoGroups(groups: List<GroupMapItem>, selected: Int, onSelect: (Int) -> Unit) {
    var open by remember { mutableStateOf(false) }
    LazyColumn(
        Modifier.fillMaxWidth().heightIn(max = 260.dp).padding(horizontal = 12.dp),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        itemsIndexed(groups) { i, g ->
            if (open || i == selected) {
                val shape = RoundedCornerShape(20.dp)
                Row(
                    Modifier.fillMaxWidth().clip(shape).background(Card)
                        .border(1.dp, if (i == selected) Blue else Line, shape)
                        .clickable { if (open) onSelect(i); open = !open }
                        .padding(18.dp),
                    verticalAlignment = Alignment.CenterVertically
                ) {
                    Text(g.remarks, Modifier.weight(1f), color = Color.White, fontWeight = FontWeight.Bold)
                    Text(if (open) "▲" else "▼", color = Blue)
                }
            }
        }
    }
}

@Composable
fun WexoNav(onHome: () -> Unit, onPing: () -> Unit, onMenu: () -> Unit) {
    val shape = RoundedCornerShape(28.dp)
    Row(
        Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 14.dp, vertical = 6.dp)
            .clip(shape).background(Card).border(1.dp, Line, shape),
        horizontalArrangement = Arrangement.SpaceEvenly
    ) {
        listOf("⌂  Home" to onHome, "⚡  Ping All" to onPing, "⚙  Settings" to onMenu).forEach { (label, action) ->
            Text(label, Modifier.clickable { action() }.padding(16.dp), color = Blue, fontWeight = FontWeight.Bold)
        }
    }
}
''')
ms=ui/'MainScreen.kt'
s=ms.read_text()
a=s.index('                            GroupTabBar(\n'); b=s.index('                        HorizontalPager(\n'); 
s=s[:a]+'''                            WexoGroups(groups, pagerState.currentPage.coerceIn(0, groups.lastIndex)) { target ->
                                scope.launch { pagerState.scrollToPage(target) }
                            }
                        }

'''+s[b:]
a=s.index('                MainBottomBar(\n'); b=s.index('                )\n',s.index('.onSizeChanged { bottomBarHeightPx',a))+len('                )\n')
s=s[:a]+'''                androidx.compose.foundation.layout.Column(
                    Modifier.align(Alignment.BottomCenter).onSizeChanged { bottomBarHeightPx = it.height }
                ) {
                    MainBottomBar(
                        displayText = displayText,
                        isRunning = isRunning,
                        isDarkTheme = isDarkTheme,
                        onAction = onAction
                    )
                    WexoNav(
                        onHome = { onAction(MainAction.LocateSelectedServer) },
                        onPing = { onAction(MainAction.TestRealAllServers) },
                        onMenu = { scope.launch { drawerState.open() } }
                    )
                }
'''+s[b:]
ms.write_text(s)
print('layout ok')

# layout: subscription cards instead of the scrolling tabs, plus a bottom nav
ms=M/'java/com/v2ray/ang/ui/mobile/main/component/MainScreen.kt'
s=ms.read_text()
s,n=re.subn(r'GroupTabBar\(\n\s+groups = groups,','WexoSubs(\n                                groups = groups,',s,count=1); assert n
s,n=re.subn(r'selectedTabIndex = (pagerState[^\n]*),\n\s+mainViewModel = mainViewModel,\n\s+onTabClick',r'selected = \1,\n                                onPick',s,count=1); assert n
a=s.index('                MainBottomBar(\n')
end='.onSizeChanged { bottomBarHeightPx = it.height }\n                )\n'
b=s.index(end,a)+len(end)
s=s[:a]+'''                Column(Modifier.align(Alignment.BottomCenter).onSizeChanged { bottomBarHeightPx = it.height }) {
                    MainBottomBar(
                        displayText = displayText,
                        isRunning = isRunning,
                        isDarkTheme = isDarkTheme,
                        onAction = onAction,
                        modifier = Modifier.consumeWindowInsets(WindowInsets.navigationBars)
                    )
                    Row(
                        Modifier.fillMaxWidth().navigationBarsPadding().padding(horizontal = 14.dp, vertical = 8.dp)
                            .clip(RoundedCornerShape(28.dp)).background(Color(0xFF0E1320))
                    ) {
                        WexoTab("\\u2302  Home") { onAction(MainAction.LocateSelectedServer) }
                        WexoTab("\\u26A1  Ping All") { onAction(MainAction.TestRealAllServers) }
                        WexoTab("\\u2699  Settings") { scope.launch { drawerState.open() } }
                    }
                }
'''+s[b:]
s+='''
@Composable
private fun RowScope.WexoTab(label: String, onClick: () -> Unit) {
    Box(Modifier.weight(1f).height(56.dp).clickable(onClick = onClick), contentAlignment = Alignment.Center) {
        Text(label, color = Color(0xFF38D5FF))
    }
}

@Composable
private fun WexoSubs(groups: List<com.v2ray.ang.dto.GroupMapItem>, selected: Int, onPick: (Int) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Column(
        Modifier.fillMaxWidth().padding(horizontal = 12.dp, vertical = 6.dp).heightIn(max = 260.dp)
            .verticalScroll(rememberScrollState()),
        verticalArrangement = Arrangement.spacedBy(8.dp)
    ) {
        groups.forEachIndexed { i, g ->
            if (open || i == selected) {
                Row(
                    Modifier.fillMaxWidth().clip(RoundedCornerShape(20.dp)).background(Color(0xFF0E1320))
                        .border(1.dp, if (i == selected) Color(0xFF38D5FF) else Color(0xFF1B2740), RoundedCornerShape(20.dp))
                        .clickable { if (open) onPick(i); open = !open }
                        .padding(18.dp),
                    horizontalArrangement = Arrangement.SpaceBetween
                ) {
                    Text(g.remarks, color = Color(0xFFEDF3FF))
                    Text(if (open) "\\u2713" else "\\u25BE", color = Color(0xFF38D5FF))
                }
            }
        }
    }
}
'''
L='androidx.compose.'
need=[L+x for x in '''foundation.background foundation.border foundation.clickable foundation.rememberScrollState foundation.verticalScroll
foundation.layout.Arrangement foundation.layout.Box foundation.layout.Column foundation.layout.Row foundation.layout.RowScope
foundation.layout.WindowInsets foundation.layout.consumeWindowInsets foundation.layout.fillMaxWidth foundation.layout.height
foundation.layout.heightIn foundation.layout.navigationBars foundation.layout.navigationBarsPadding foundation.layout.padding
foundation.shape.RoundedCornerShape material3.Text runtime.Composable runtime.getValue runtime.setValue runtime.mutableStateOf
runtime.remember ui.Alignment ui.Modifier ui.draw.clip ui.graphics.Color ui.unit.dp'''.split()]
add=''.join(f'import {x}\n' for x in need if f'import {x}\n' not in s)
ms.write_text(s.replace('import ',add+'import ',1))
print('layout ok')
