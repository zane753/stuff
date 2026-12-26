# skill demo 15s

> 本目录只交付成片。源码（合成、score、音源）不在公开版本里；下面提到的文件名描述它是怎么做的。

成片：`skill-demo.mp4`

## 怎么做的（摘自合成头部）

```text
节拍表——从零搭起的操作演示：无实拍、无图片。每个像素都是这里画的 DOM；每个动作都是 OM.*。
节奏取自实测的 Shipper 参考片（references/reference-deconstruction.md）：约 1/3 静止、爆发段里的撞击、大底上的小 UI。

 t            节拍                                         动作                                  带进下一拍的东西
 0.15–1.35    "A launch video from one prompt."            wordRise ×3，静止停顿                  "one prompt." 滑进输入框，框在它周围长大（morphRect）
 1.95–4.70    输入框：聚焦、"/om"、skill 菜单过滤、          cursor、press、popIn、弹簧重排、      选中的行化作胶囊飞进输入框；发送
              选中、提示词打出、发送                         typeOn
 4.70–6.40    输入框缩成已发送消息；一张卡从胶囊里           morphRect ×2、tick ×4、微光            卡片折成一行（morphRect）
              长出来：skill 已加载
 6.40–8.30    Agent 工作：工具调用流式输出、渲染进度、        popIn、加载圈 → 勾、进度                launch.mp4 胶囊长成播放器（morphRect）
              verify PASS
 8.30–11.95   手点播放：结果——太阳落在标题上、舞台打开、      press、hop、impactSplit、iris、        （撞击）
              折成印章、名字升起；静止停顿                     gather、maskRise
 11.95–12.95  ONE PROMPT. / ONE SKILL. / ZERO ASSETS.      断奏硬切（爆发）                       （落版）
 12.95–15.00  onetake — motion films from a prompt         letterDrop、wordRise、静止停顿
```
