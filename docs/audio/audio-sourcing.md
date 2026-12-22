# 音频素材调研与候选

> 六个子代理分别查环境音、音乐床、界面音效、乐器音源、素材站授权、合规要求。
> 这一页只记结论与已核实的来源；没有下载的就不写“已下载”。
> 现行音频仍是 `tools/build_audio.py` 的程序合成音，还没有替换。

## 一、可用来源（授权已核实）

| 类别 | 候选 | 授权 | 取用方式 |
| --- | --- | --- | --- |
| 环境音 | Freesound：海浪、夜海＋强风、雨、室内底噪、窗缝风 | CC0 1.0 | 需登录，不能自动下载 |
| 音乐床 | OpenGameArt：Emotional piano loop、Eyes of the Ocean、Unsteady Piano | CC0 1.0 | 有直链 |
| 界面音效 | Kenney《Interface Sounds》《UI Audio》 | CC0 1.0 | 浏览器下载 |
| 纸声 | OpenGameArt《10 Book Page Flips》 | CC0 1.0 | 有直链 |
| 钢琴音源 | Salamander Grand Piano V3（CC BY 3.0）／ Upright Piano KW（CC0） | 见左 | freepats.zenvoid.org |
| 渲染工具 | sfizz（BSD-2）／ FluidSynth（LGPL-2.1+） | 见左 | 仅作构建工具时不随包分发 |

## 二、明确排除

- **Mixkit 音乐**：授权页把“Video Games”列为禁止用途，直接排除。它的音效可以用于游戏。
- **Free Music Archive 的 NC／ND**：不可商用或不可改编，一律不要。
- **Pixabay**：不是 CC 许可，且曲目可能被 Content ID 认领；即使合法使用也会被平台误伤。
- **OpenGameArt 上的 GPL／CC-BY-SA**：传染性授权，与闭源发行不合。

## 三、已拉到本机检查的两条（在 `.work/audio_dl/`，未入库）

| 文件 | 来源 | 时长 | RMS | 峰值 | 频谱质心 | 首尾差 |
| --- | --- | --- | --- | --- | --- | --- |
| `piano_loop.wav` | OpenGameArt · Emotional piano loop（CC0） | 27.8s | −31.1dB | −16.1dB | 512Hz | 0.0047 |
| `eyes_ocean_loop.wav` | OpenGameArt · Eyes of the Ocean（CC0，由 FLAC 转 WAV） | 76.8s | −22.4dB | −6.1dB | 475Hz | 0.0044 |

技术读数：

- 两条的首尾差都很小，循环点大概率接得上；仍要在接缝处做 10ms 交叉淡化。
- 钢琴的响度已经接近本作音乐床（−30～−32dBFS），海洋那条要压低约 10dB。
- 两条质心都在 500Hz 上下，属于暗色、克制的音色，和本作的频谱目标同向。

## 四、建议的接入方式（待试听）

- `mus_hall`／`mus_room`／`mus_dust`：钢琴 loop，按房间做不同的低通与混响长度。
- `mus_sea`／`mus_night`／`mus_end`：海洋 loop，夜与终章各压暗一档。
- `mus_dread`：保留现有的“逼近”床，或把钢琴 loop 降调后叠一层持续音。
- 环境音：Freesound 需要登录，暂时保留现有合成循环，或另找有直链的 CC0 实地录音。
- 界面音效：Kenney 包需要浏览器下载；纸声有直链，可以先用。

## 五、授权合规

- CC0 不强制署名，但建议在致谢里写“素材名／作者／来源／CC0 1.0”。
- CC-BY（Salamander 钢琴）必须署名，并在游戏内可见的 credits 里写清作者与许可链接。
- 发行包要新增 `game/audio/LICENSES/`（CC0 与 CC-BY 全文）与 `ATTRIBUTION-AUDIO.md`。
- `README.md` 的“授权”节和 `BB_CREDITS_LINES` 都要改；`audit_dist.py` 要加“音频清单 ↔ 文件 ↔ 许可”的一致性检查。

## 六、进度

已接入：

- 七床音乐与四条纸面音效已由 CC0 实地录音替换，成品在 `game/audio/*_real.*`，
  由 `tools/build_audio_external.py` 重建；`BB_MUS_FILE` 与 `BB_SFX_FILE` 指向它们。
- 授权记录在 `game/audio/ATTRIBUTION.md`，README 的“声音／授权”两节已同步。
- 环境音仍是合成循环：Freesound 需要登录，无法自动下载；要换得先解决取用方式。
- 最终好不好听仍需人耳判断：`.work/audition/index.html` 可以并排试听。
