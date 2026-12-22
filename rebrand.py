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
