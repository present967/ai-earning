# 短片提示词手册 — 视频 / 配音 / Mega Prompt 全套写法

- 日期：2026-12-04（老板 2026-12-04 定：团队要自己学会写提示词，不只抄现成的）
- 用途：公司漫剧承制、短视频代做、塔猴试稿三条线的提示词工作手册。写新提示词时先翻这本，不要从零空想、不要只抄一条现成的。
- 配套：配音实测诊断与逐句重录方案见 `ai-shorts-voice-study.md`；审美与故事结构见 `manhua-aesthetics-study.md`；动作规律见 `short-drama-motion-study.md`。

## 诚实标注：每条东西从哪来

- = 读过原文全文，下面引的是原话或原文结构。包括：`universal-video-skills` 全套（video-prompt-craft / cinematic-direction / character-consistency / dialogue-and-audio / story-and-shots，本地已装）；`muse-video-skill` SKILL.md + `model-compiler.md`（本地已装）；`ecommerce-video-skills` 两个子 Skill（本地已装）；`animated-short-film` SKILL.md（本地已装，越南语，已翻译）；`mromidev/claude-animated-shorts` SKILL.md（通过 alyn.dev 镜像读过全文）；`ai-shorts-voice-study.md` 第三节（CosyVoice 3 / Kokoro / ElevenLabs / Veo / 可灵 / 即梦原文抄录）；塔猴试稿最终脚本与 refs README（本地）；三部样片大纲（`manhua-aesthetics-study.md`）。
- = 只读过搜索摘要/二手转述，没读全文。下面凡是标的，用之前要去读原文核对。包括：`jnMetaCode/ai-shortfilm-prompts`（5 段式结构、单句 magic prompt）；dev.to 六段式公式；editlogic.io 七段式 brief；soundverse.ai 提示词技巧汇总；`Awesome-muse-video-prompts`（只读了 README 开头）。
- = 明确知道的缺口，见末节。不要假装这些已经会了。

## 总纲：写提示词的十条铁律

1. **先定再写**：先定画幅（9:16 还是 16:9）、先定风格锁、先定角色资产，再写任何一镜的提示词。没锁的东西，模型每镜都会重新发明一遍。
2. **说模型能看见的东西**：动词要具体（"他拇指敲了两下杯子"），不要写情绪形容词（"他很紧张"）。内在状态必须翻译成身体和物件。
3. **一镜一动作、一镜一运镜**：一个镜头只做一个动作、只用一种运镜；超过 5 秒的动作要拆成带时间戳的 beats（每段 ≤5 秒）。
4. **数字和位置是钉子**：人数、数量、左右位置、时间点都要写死。没钉住的东西模型会丢、会翻倍、会左右颠倒。
5. **角色描述原样粘贴**：同一角色在所有镜头里用同一段文字，一个字都不要改写。改写就是换人。
6. **图生视频只写动作**：首帧图里已经有的东西（长相、场景、风格）不要再描述，只写"从这帧开始，发生什么"。
7. **限制和正面提示词一样重要**：每镜都要带 Avoid / 负面词。限制不要钱，重拍才要钱。
8. **一次只改一个变量**：生成错了，改一个空位再生成。一次改三处，永远不知道是哪处修好的。
9. **台词先算时间再写**：中文对白按 3–3.5 字/秒反推字数（mromidev 英文是 3.7 词/秒）；一句塞不进它的时间，就改台词，不要改时间。
10. **同一句 2–3 次还不对就回头改剧本/提示词**，不要反复重录、反复重生成。问题在方案，不在运气。

---

## 一、视频生成提示词怎么写

### 1.1 我们的主语法：八槽 shot-brief

一镜一 brief，八个槽，按这个顺序写（顺序就是导演想一镜的顺序）：

```
[时长 + 画幅]. [主体] 在 [场景] 做 [可见动作].
Camera: [景别 + 运镜].
Beats: [带时间戳的动作分解].
Audio: [对白 + 音效 + 环境音].
Preserve: [必须保持不变的东西].
Avoid: [要杜绝的翻车].
```

| 槽 | 写什么 | 反例 |
|---|---|---|
| 时长 + 画幅 | `8s, 9:16.` 两个都写死。30 秒的故事 = 4 个 brief，不是 1 个 | 只写"短视频"，不写时长和画幅 |
| 主体 | 一次描述，写死外貌：年龄、体型、衣服、标志物。这段文字以后每镜原样粘贴 | "一个漂亮女孩"（每镜都会变一个人） |
| 可见动作 | 只有镜头能看见的。"他紧张"不行；"他拇指敲了两下杯子，没喝"才行 | 写心理活动、写"氛围感" |
| 场景 | 地点、时间、天气、关键道具，细到堪景能找到地方 | "便利店"（哪家？几点？什么光？） |
| Camera | 景别 + 运镜，先写景别再写运镜。相机不动要写 `locked off`，静止本身是一个决定 | 不写运镜（模型会自己乱动） |
| Beats | 时长切成带时间戳的小块：`0–3s: 她进门；3–6s: 她停在柜台前；6–8s: 她抬头看镜头`。每块 ≤5 秒 | 一整段写"她走进来然后坐下聊天" |
| Audio | 先写对白（写清谁说、原话），再写音效，再写环境音。模型不做音频时这个槽也要写——它逼你想清楚这场戏"听起来"什么样 | 只写画面，不管声音 |
| Preserve | 本镜和跨镜不能变的东西：脸、衣服、人数、屏幕方向、产品几何 | 不写（漂移就是从这里开始的） |
| Avoid | 预先堵住的翻车：`no morphing faces, no extra fingers, no text on signs, no camera shake` | 只写"高质量"这种空话 |

**对照语法（知道有就行，不用换）：** muse-video-skill 的六段式 Subject + Action + Scene + Camera + Lighting + Style（配 Seedance 2.0 用，见 `model-compiler.md`）；dev.to 六段式 Subject / Action / Place / Camera / Light+Style / Sound；editlogic.io 七段式 Subject / Action / Setting / Camera / Lighting / Style / Constraints。三家说的是一回事：主体、动作、场景、镜头、光影、风格、限制，一个都不能少。我们的八槽就是把"声音"和"保持项"单独成槽，更适合对白驱动的漫剧。

### 1.2 运镜词：每镜三个决定——多大、多高、动不动

**景别（多大）：** establishing（全景定场）/ wide（全身）/ medium（腰部以上，对话主力）/ medium close-up（胸部以上）/ close-up（脸占满框，情绪）/ extreme close-up（眼睛、手、钥匙——标点，不是正文）/ insert（关键物件：信、伞绳、票）/ over-the-shoulder（过肩对话，带地理关系）。
**角度（多高）：** eye level（中性，默认也要主动选）/ low angle（压迫、仰视）/ high angle（脆弱、渺小）/ bird's eye（俯视格局）/ Dutch（倾斜，不安，少用）/ POV（主观，模型很容易漂出 POV，慎用）。
**运动（只选一种）：** locked off（静止，写明）/ push in（推近：领悟、亲密、恐惧，慢）/ pull back（拉远：孤独、揭示）/ track（跟拍）/ pan（左右摇）/ tilt（上下摇）/ crane（大摇臂开场结尾）/ orbit（环绕，审视）/ handheld（手持，要写 `subtle handheld`，不写限定词模型会晃过头）/ whip pan / crash zoom（转场标点，不用在 beat 中间）。
**镜头质感：** 写焦距不写形容词——`35mm` 自然透视、`50mm` 标准、`85mm` 压缩背景显亲密；`shallow depth of field / f/1.8`（主体锐、背景化开，是最快的"电影感"开关）；`deep focus`（全锐， tableau）；`anamorphic`（宽银幕耀斑，用了就全片都用）。

**运镜的动机：** 相机动，是因为故事动了——推近给"领悟"，拉远给"孤独"，跟拍给"追赶"。没有动机的运动看起来像屏保。**一镜只用一种运镜**，两种运动塞进 8 秒一定糊。

**竖屏 9:16 特别注意：** 景别要比横屏收紧半档（竖屏 wide 显空，medium 才够满）；推镜幅度要小（竖屏推快了容易晕）；人物不要贴边站，字幕区（底部约 15%）不要放关键动作和脸。

### 1.3 光影与风格锁：光是一切，风格只锁一行

**时间：** blue hour（日落后天黑前：蓝调环境 + 暖色实用光，浪漫忧郁）/ golden hour（低暖阳、长影，最宽容也最滥用）/ harsh noon（硬光生曝）/ overcast（柔和无方向，自然主义）/ night + practicals（霓虹、路灯、电视光——写清光源本身："被一台自动售货机照亮"就是一整场戏）。
**光源：** 点名写出来。`window light from frame left` 胜过"好看的光"。可用光源：窗、门、霓虹、路灯、蜡烛、电视/屏幕光、车头灯、手机屏幕。**一个有动机的光源像真的；三个没动机的光源像游戏。**
**光质：** hard（硬影、高反差：百叶窗阳光、裸灯泡）/ soft（漫射、柔影：阴天、大窗）/ rim（轮廓光，主体和背景分离，最便宜的电影感）/ silhouette（剪影）/ chiaroscuro（深影 + 雕刻式高光）。
**色彩：** 只定色板，不定感觉。teal and orange（大片默认，衬肤色）；warm monochrome（记忆、年代感）；cold desaturated（惊悚、冷峻）；neon-noir（品红/青饱和对黑）；pastel / high-key（喜剧、明亮）；**胶片型号当速记**：`Kodak Vision3 500T`（暖钨丝夜景）、`Fuji 400H`（柔和日光）、`Tri-X / HP5`（硬黑白）、`expired 35mm`（偏色、慎用）。
**风格锁（style lens）写法：** 一行具体 token，全片每镜原样粘贴，只锁一次：
> `Style: 1970s paranoia thriller: 35mm, natural light, zoom lenses, muted warm grade, subtle grain.`
"电影感、忧郁"不是锁。**一个项目只用一个 lens；先拿一个全景 + 一个特写试 lens，两个都对了再往下做。**

**我们三部样片的风格锁（已定，直接用）：**
- 《雨夜便利店》：暖黄便利店灯光 + 冷蓝雨夜，`warm tungsten interior vs cold blue rainy night, 35mm, shallow depth of field, muted teal-orange grade, soft film grain`。
- 《值夜班的第一条规则》：手电唯一暖光 + 展柜冷光，`cold desaturated blue-black, single warm flashlight beam as only practical, hard shadows, deep blacks, low-key horror`。
- 《巷口那家不存在的面馆》：暖黄灯笼 + 雾夜青石板，`warm lantern glow vs cold foggy blue night, soft diffused light, muted warm grade, mist, cinematic`。

### 1.4 角色一致性怎么锁：注册表 + 原样粘贴 + 参考图

1. **先注册再生成**：每个重复出现的角色、产品、关键道具，先进资产登记表（asset registry）：一个 ID + 一段 frozen 描述 + 一张参考图。登记表是唯一真源。
2. **描述写死、原样粘贴**：reference sheet 只写稳定的东西（脸、体型、头发、固定服装），不写表情、姿势、光线（那些是每镜的 beat 里写的）。每镜写资产 ID + 粘贴 frozen 描述，**不改写、不概括、不"优化"**。两镜描述不一样，就是两个人。
3. **参考图优先于文字**：模型支持时一定挂参考图（角色 sheet 排第一，再挂首帧、尾帧）。图锁身份比文字牢得多。Animated Short Film 的强制顺序：1. 本镜角色的 character sheet → 2. 首帧 keyframe → 3. 尾帧 keyframe，再写 prompt 文本。顺序颠倒角色就漂移。
4. **产品也是角色**：瓶子、贴片、logo 同样锁死几何、颜色、标签位置。产品镜头一律以真实照片当首帧，**产品上的文字和数字全部后期叠加**，不靠模型渲染文字（模型写字必乱码）。
5. **每镜都要验接缝**：在每个镜头的接缝处检查身份。接缝处发现漂移是重拍，交付时发现是灾难。
6. **角色越少越稳**：每多一个常驻角色，漂移面就翻一倍。能 2 个人讲完的故事不要写 4 个。

### 1.5 一镜一动作的写法 + 图生视频的减法

**文生视频（T2V）：** 写全八槽。动作要拆成 beats，每块 ≤5 秒；单段 3–5 秒稳定性最高（可灵铁律：一条 8 秒的镜头按 3–5 秒切开跑再接起来，比一次生成 8 秒稳得多）。
**图生视频（I2V）：减法原则。** 图里已经有的东西（长相、场景、风格）一律不写，只写图里没有的东西：**动作**。剩下的就是一段短而密的提示词：动作 + 运镜 + 时间 + 音频 + Preserve + Avoid。
> 例（同一镜改写成 I2V）：`From this still moment, motion begins: Mara weaves between the stalls (0–3s), slows at the dumpling cart as steam washes over her face (3–6s), then looks up into the lens and smiles, barely (6–8s). Camera: slow tracking move keeping pace on her left, locked horizon. Audio: sizzle and chatter, rain on canvas awnings. Preserve: Mara's face, copper bob, and olive bomber jacket exactly as in the anchor frame; three stalls on her right. Avoid: morphing faces, extra limbs, camera shake, slow motion.`
注意：没有再描述她的外貌和市场——图里已经有了。开头用 `From this still moment,` / `As motion begins,` 告诉模型"动起来，不要重新解释这张图"。
**I2V 纪律：** 首帧质量就是天花板（清晰、光好、框里无文字 logo、主体清楚）；身份关键的镜头单段 ≤5 秒，长镜头用每段尾帧当下一段首帧；特写优先动相机不动物体（推镜/环绕最稳，主体大动作最容易漂）；**每段尾帧都存下来**，它是下一镜的锚点；一镜只做一个动作。

### 1.6 负面词块：项目级通用块 + 每镜追加

**项目通用块（每镜都贴，只加不减）：**
> `Avoid: extra fingers, extra limbs, distorted hands, morphing face, asymmetrical eyes, warping background, sliding feet, flickering objects, gibberish text, distorted logos, watermark, subtitles burned in, camera shake, sudden zoom, oversaturated, plastic skin, airbrushed, changing clothes, changing hairstyle, face swap.`
分类记忆法：解剖（多指、多肢、融脸）/ 物理（背景扭曲、脚打滑、闪烁）/ 文字（乱码、logo、水印、烧录字幕）/ 相机（抖、突 zoom）/ 质感（过饱和、塑料皮）/ 连续性（换衣、换发型、换脸）。
**没有负面词字段的模型**：把限制折进主提示词写成 `Avoid:` 一行，效果弱一点但仍有用。
**失败长清单（每次生成翻车就往里加一条，这是团队资产）：** 脸漂移→冻结描述 + 参考图；手畸形→手要简单有事做（"手裹着杯子"），别给手部特写，负面词加 `distorted hands`；中途融脸→beats 切短（≤5s）+ `locked` 镜头 + 负面词 `morphing face`；招牌乱码→负面词 `no readable text` 或招牌失焦/斜角，或后期贴真字，**不要跟它死磕**；数量漂移（3 个摊变 2 个又变 4 个）→正文和 Preserve 里都写死数字；脚打滑→写明接触点（"靴子踩在湿沥青上"）、放慢动作、别做快速横移；背景呼吸→`locked off` 或慢运镜 + 负面词 `warping background` + 简化背景；物理穿帮（穿模、水不对）→简化交互，一个物件一个动作，复杂交互是当前模型的边界，绕开它；屏幕方向翻转（出画右、进画左）→每镜写死出画方向，分镜表里单列一栏；对白对不上→对白写进 timed beats、台词短、默认后期配音（不要依赖模型原生音频）。
**止损规则：** 同一镜改提示词两次还不对，就改方案：简化动作、缩短片段、换图生视频锁首帧、或者剪掉它。提示词不是万能的，知道哪些镜头不该拍也是一种能力。

### 1.7 能直接套用的模板（5 条）

**模板 A — 文生视频八槽（通用，T2V）**
```
[8s, 9:16]. [主体:年龄+外貌+服装+标志物] performs [一个可见动作] in [场景:地点+时间+天气+道具].
Camera: [景别], [一种运镜], [焦距], [景深].
Beats: 0–3s: [动作1]; 3–6s: [动作2]; 6–8s: [动作3/收尾].
Audio: [说话人] (语气): "[原话]". Foley: [音效]. Ambience: [环境音].
Preserve: [角色脸/服装/人数/方向] exactly as described; [数量/位置] unchanged.
Avoid: [项目通用负面块] + [本镜特有翻车].
Style: [风格锁一行].
```

**模板 B — 图生视频动作版（I2V，主力）**
```
From this still moment, motion begins: [动作拆成 beats, 0–3s / 3–6s / 6–8s].
Camera: [只写运镜], locked horizon.
Audio: [对白 + 音效 + 环境音].
Preserve: [角色/服装/道具] exactly as in the anchor frame; [数量/位置].
Avoid: [项目通用负面块].
```
（不写长相、不写场景、不写风格——图里都有。）

**模板 C — 竖屏 9:16 漫剧对白镜（我们的主力）**
```
[8s, 9:16 vertical, 1080x1920]. [角色A frozen 描述] and [角色B frozen 描述] in [场景], [时间], lit by [光源].
Camera: medium close-up, slow push in, 35mm, shallow depth of field.
Beats: 0–3s: [角色A 动作]; 3–6s: [角色B 动作 + 说话]; 6–8s: [反应/收尾].
Audio: [角色B] (语气): "[一句台词，不超过 15 个字]". Foley: [音效]. Ambience: [环境音].
Preserve: both faces and outfits identical to reference sheets; [人数/方向].
Avoid: morphing faces, extra fingers, gibberish text, camera shake, plastic skin.
Style: [本片风格锁一行].
```

**模板 D — 产品/物件特写镜（塔猴试稿、广告）**
```
[6s, 9:16 vertical, 720p]. [产品 frozen 描述:材质+颜色+标签] on [背景], lit by [光源].
Camera: close-up, slow push in, 50mm, shallow depth of field.
Beats: 0–2s: [产品静置]; 2–4s: [手/动作进入]; 4–6s: [产品转向镜头/亮起].
Audio: VO (warm, clear): "[一句卖点，不超过 12 个词]". Foley: [音效].
Preserve: product geometry, label and logo exactly as in the reference photo; no model-generated text.
Avoid: gibberish text, distorted logos, warping, extra fingers.
Style: [本片风格锁一行].
```
（产品镜头一律以真实照片当首帧；产品上的文字数字后期叠加。）

**模板 E — JSON 版（多镜项目、要留版本记录时用）**
```json
{
"duration_sec": 8, "aspect_ratio": "9:16",
"subject": {"description": "[角色 frozen 描述]", "reference_id": "[资产 ID]"},
"setting": "[场景]",
"camera": {"framing": "[景别]", "movement": "[一种运镜]"},
"beats": [
{"t": "0-3s", "action": "[动作1]"},
{"t": "3-6s", "action": "[动作2]"},
{"t": "6-8s", "action": "[动作3]"}
],
"audio": {"dialogue": [{"speaker": "[角色]", "line": "[台词]"}],
"foley": ["[音效]"], "ambience": "[环境音]"},
"preserve": ["[保持项1]", "[保持项2]"],
"avoid": ["morphing faces", "extra limbs", "readable text on signs"]
}
```
JSON 的好处：改动可 diff、可校验（beats 加起来等于时长吗？必填字段齐了吗？）、可交给脚本批量生成。先写 JSON 再转 prose，不要反过来。

---

## 二、配音提示词怎么写

### 2.1 总原则：先录参考，再写指令

CosyVoice 3 克隆的不只是音色，语速、语气、音高起伏都会被参考录音影响。Terry 实测原话：
> `想要什么语气，就录什么语气：想让台词听起来生气，就录一段生气的参考音频；要温柔、慢慢说，参考也要慢慢念。同一个角色可以准备好几段参考，比如平静、激动、说悄悄话时各录一段。`
> `参考录音的毛病也会被复制：念得太快、太平淡，或者有回声、杂音，克隆出来也一样。`
**所以顺序是：先换参考录音的语气，再换指令。** 换 prompt 不如换参考录音。没有真人录音时，先用 Edge-TTS 云希/晓晓以慢速生成对照版参考音频（只作 prompt 用，不作交付音）。
一个角色一个固定音色（voice lock），全片不换；每句一个 Direction，不要整片一个 seed 了事。

### 2.2 CosyVoice 3：格式与指令写法

**固定格式（必抄）：**
> `You are a helpful assistant.<|endofprompt|>`
指令要写成 `"You are a helpful assistant. 请用广东话表达。<|endofprompt|>"` 这样。
**三种调用：**
- `inference_zero_shot(台词, SYS+转写文本, 参考音频)` — 声音克隆，相似度最高，需要参考音频的转写文本。
- `inference_cross_lingual(SYS+台词, 参考音频)` — 不需要转写文本，适合跨语言；我们 v3 男声第 2 轮就是用它干净的 prompt 音频翻盘的。
- `inference_instruct2(台词, 指令, 参考音频)` — 用一句话指定方言、语速、情绪。**我们主力用这个。**
**仓库自带指令清单（原样抄录，挑着用）：**
> `请非常开心地说一句话。` / `请非常伤心地说一句话。` / `请非常生气地说一句话。` / `Please say a sentence as loudly as possible.` / `Please say a sentence in a very soft voice.` / `请用尽可能慢地语速说一句话。` / `请用尽可能快地语速说一句话。` / `请用广东话表达。`
实测数据（Terry）：同一句不加指令约 4–5 秒；加 `请用尽可能慢地语速说一句话。` 变 8.2 秒；英文 `Please say a sentence as slowly as possible.` 变 8.5 秒；**繁体指令几乎没效果（5.3 秒），指令别用繁体写。**
**自定义情感（原样抄录，写描述不要只写情绪词）：**
> `speak slowly and gently` / `sound excited` / `whispering, afraid of being overheard` / `quiet and trembling`
原文建议：`"quiet and trembling"比"sad"提供的信息更多。` / `一次只标注一句话` / `让停顿分担一部分表达` / `自定义情感要简短`（不超 100 字符）。六种预设情感：开心、悲伤、愤怒、恐惧、惊讶、厌恶。
**停顿标记：** 在转折前或句子后插入 0.25 到 2 秒的停顿（0.25、0.5、1、1.5、2 秒）。标点本身在 CosyVoice 里不产生停顿（已验证两次），**停顿要靠拆句 + 混音 adelay，不要靠标点**。
**标签与发音：** `[breath]`（换气）、`<laughter>…</laughter>`（边笑边说）、`<strong>…</strong>`（加重语气）。但 Terry 实测原话：`说实话，我完全听不出换气和笑声。至少在这次测试里，这些标签没有明显效果，别抱太高期望。`
**多音字禁区（团队血泪教训）：不要用拼音标注硬纠多音字。** 实测 `[h][uán]` 写在"还"前面会导致读两遍（"伞不用还还了"）。最稳是改词避开多音字；改不了的（第 4 句"还"），必须人耳验音。ASR 分不出 huán/hái。
**微调三法：** 用 speed 参数直接调快调慢；用 `inference_instruct2` 发指令；或者改用 `inference_cross_lingual`。
**合成成本：** 1 句约 3 秒台词要约 3 分钟（实时率约 55 倍），5 句全片约 25 分钟，后台挂着跑。同一句 2–3 次还不对就回头改 Direction/参考录音，不要反复重录。

### 2.3 Kokoro：只认标点，不认标签

**中文 8 音色（Kokoro-82M-v1.1-zh，原样抄录）：**

| Voice ID | 名字 | 描述 | 评级 |
|---|---|---|---|
| `zf_xiaobei` | 晓蓓 | Young, energetic | B |
| `zf_xiaoni` | 晓妮 | Clear, friendly | B+ |
| `zf_xiaoxiao` | 晓晓 | Soft, gentle | B |
| `zf_xiaoyi` | 晓艺 | Professional, articulate | A- |
| `zm_yunjian` | 云健 | Strong, confident | B- |
| `zm_yunxi` | 云析 | Warm, professional | B+ |
| `zm_yunxia` | 云夏 | Calm, steady | B |
| `zm_yunyang` | 云阳 | Resonant, deep | B- |

推荐原话：`Natural speech: zf_xiaoyi (female) or zm_yunxi (male)` / `Gentle/soft content: zf_xiaoxiao (female) or zm_yunxia (male)`。
**给我们的映射：** 磁性男声最接近 `zm_yunyang`（Resonant, deep）+ `zm_yunxi`（Warm, professional，评级最高 B+）；自然女声最接近 `zf_xiaoyi`（Professional, articulate，评级最高 A-）+ `zf_xiaoni`（Clear, friendly）。**中文 8 音色评级普遍只有 B/B+，不要期待单靠换音色就解决"怪"。** 本地只有 `zf_001`、`zm_009` 两个文件，全套有名音色需下载核实听感。英文磁性男声（`am_onyx` 等）中文不能用，每个音色只说自己的语言。
**标点就是提示词（原样抄录）：** `.` 长停顿、语调完全重置；`,` 短换气、保持流动；`...` 拖尾停顿 0.5–1 秒、音调下落，适合戏剧节拍；`-` 轻微括号停顿；`;` 中等停顿；`:` 带期待的停顿；`?` 疑问上扬；`!` 能量提高（一个就够，堆 `!!!` 不会更响）；双换行 = 强段落边界。
**禁区原话：** `Kokoro reads punctuation and nothing else. The model ignores SSML tags, emotion markers like [happy], and ALL CAPS entirely.` 方括号情绪标签会被当成音标读出来，SSML 会被当成字面文本。
**速度与分段：** speed 0.5–2.0，默认 1.0，有声书风格试 0.9；每段 <500 字；角色对白每角色单独调用、不同音色，再拼合。

### 2.4 Edge-TTS：快、自然，只作小样和参考

中文音色：晓晓 `zh-CN-XiaoxiaoNeural`（女，温暖）、云希 `zh-CN-YunxiNeural`（男）、云健 `zh-CN-YunjianNeural`（激情促销）、云扬 `zh-CN-YunyangNeural`（专业讲解）、晓艺 `zh-CN-XiaoyiNeural`（女，亲切）。语速 `+5%`～`+15%` 最像口播，超过 `+20%` 会显得赶；声音太平就换 `YunjianNeural`/`XiaoyiNeural` 或 `--pitch "+5Hz"`，句尾用问号/感叹号。
**口播稿改写规则（原样抄录，写给 TTS 的文本要先改写）：** 数字写成读法（`2核8G` → `两核八G`；`24h` → `二十四小时`）；一句只说一件事，逗号就是换气点，句末用句号/问号让语调落下来；去掉书面词（"此款产品具有…"→"这只杯子…"）；英文品牌名读错就用拼读/谐音写进 `line`，`sub` 保留正确拼写。
**限制：商用权利不明**（微软服务条款没明确给免费层商用权）；不能克隆指定音色；不能精细控制停顿/多音字。**只作内部小样/试听/参考录音，不作交付主音色。** 先试听 2 句确认音色/语速再批量。

### 2.5 ElevenLabs / Fish / Gemini 标签：只作对照，不要当免费方案

ElevenLabs 格式：`[tag] 对话文本`，如 `[excited] 我拿到角色了。`、`[whispers] [tense] 我们得离开。现在。`、`[sad] [hesitant] 我觉得这行不通。` 关键标签：`[warm]` 温柔 / `[hesitant]` 欲言又止 / `[relieved]` / `[tense]` / `[sigh]` / `[gasps]` / `[whispers]` / `[drawn out]` / `[dramatic tone]` / `[pause]` / `...` 犹豫拖尾。组合建议原话：`[whispers][tense] 或者 [hesitant][nervous] 给模型两个线索进行融合。` 参数参考：Stability 降至 20–30%，`稳定度 30% + 相似度 70% 能产生"有温度但不失真"的朗读效果`。ElevenLabs 付费（免费版每月 10,000 字符），按公司免费优先原则只能作对照学习。
Fish Audio Drama 3：`[压低声音，强忍怒火] 我告诉过你别再回到这里。` / `我等了一整晚。 [pause] [sigh] 而你一个电话都没打。` 只学"把指导词放在它发生的位置、一次只改少数词"的写法。
Gemini 语音：`请用温暖而缓慢的语气说这句话，就像在安慰一个孩子：风暴已经过去了。你现在安全了。` 网页版已接通，可先听"理想语气长什么样"再回 CosyVoice 复现。
**不要把这套标签贴进 CosyVoice/Kokoro：** 三者标签不通用。CosyVoice 的是 `[breath]` / `<laughter>`，Kokoro 完全忽略方括号。

### 2.6 男主角提示词模板（沈聿：磁性、低、慢、克制）

**Voice lock（全片固定，原样用）：**
- CosyVoice 3：沈聿 seed 42；prompt 音频用干净男声（cross_lingual_prompt.wav 前 3.2s，F0 约 141 Hz，ASR 完整正确）。**不要用默认女声 prompt 素材**（v3 教训：旧版男声 F0 265–285 Hz 实际是女声区）。
- 参考录音：一段"慢、低、带气声、每句后有停顿"的男声；没有真人录音时先用 Edge-TTS 云希慢速版生成对照版。
- 音色目标：F0 中位 115–130 Hz，音域 ≥60 Hz（不要太平）；问句句尾上扬，陈述句句尾下沉。
**Instruction 模板（instruct2，每句套 Direction）：**
> `speak slowly and gently, low warm voice, a little shy smile, 请用尽可能慢地语速说一句话。`
变体（按情绪换最后一截）：克制心思用 `low and calm, quietly hopeful, 句尾沉下去。`；挽留高潮用 `hesitant and tender, 请用尽可能慢地语速说一句话。The question rises at the end.`；自嘲用 `low warm voice, a little shy smile`。
**逐句示例（雨夜便利店，全片 5 句里的 3 句男声）：**
- L2「第三次了，每次下雨都来你这儿。」：Instruction 上文模板；文本 `第三次了，[停顿 0.4 秒]每次下雨都来你这儿。`；目标：语速 ~3.2 字/秒，逗号停顿 0.3–0.5s，F0 范围 ≥60 Hz。
- L4「明晚还下雨。」：Instruction `speak slowly and gently, low and calm, quietly hopeful, 句尾沉下去。`；文本不变，不用拼音标注；目标：F0 115–125 Hz，"还"人耳复核 hái，开头 0.6s 无废音。
- L5「伞你留着，人能不能留下？」：**单次合成整句**（不再拆两段，拆段是音高断裂的根因）；Instruction `speak slowly and gently, hesitant and tender, 请用尽可能慢地语速说一句话。The question rises at the end.`；文本 `伞你留着……人，能不能留下？`（省略号 = 约 0.5 秒停顿）；目标：后半句 ≤3.5 字/秒，逗号停顿 0.5s，句尾上扬，与 L2/L4 同一音高组（F0 中位相差 ≤10 Hz）。
**验收（每句必查）：** ASR 文本一致、无多余音节；句尾走向对（问句升、陈述句沉）；语速达标；跨句 F0 中位相差 ≤10 Hz；整片通听一遍再送评审。

### 2.7 女主角提示词模板（林晚：明亮、温暖、像说话不是朗读）

**Voice lock（全片固定）：**
- CosyVoice 3：林晚 seed 7；prompt 音频用干净女声（不要用含 BGM 的 v1 截句当 prompt——v3 教训：出 4.8s 低鸣，ASR 只听出乱码）。
- 参考录音：一段"轻、暖、像说话不是朗读"的女声；没有真人录音时先用 Edge-TTS 晓晓慢速版生成对照版。
- 音色目标：F0 中位 240–260 Hz，音域收窄到 60 Hz 以内（不要大起大落）；**问句句尾上扬、陈述句句尾下沉**（这是"怪"的根因：L1 问句尾大跌 −66.4 Hz、L3 陈述句尾反上扬 +13.5 Hz）。
**Instruction 模板（instruct2）：**
> `Please say a sentence in a very soft voice, speak slowly and gently, warm and certain, like handing someone an umbrella.`
变体：随口打趣用 `like a casual question between friends, with a light smile.`；了然温柔用 `warm and certain`。
**逐句示例：**
- L1「你又没带伞？」：Instruction `Please say a sentence in a very soft voice, speak slowly and gently, like a casual question between friends, with a light smile.`；目标：语速 ~3.5 字/秒，句尾上扬，音域 ≤60 Hz。
- L3「这把伞，上周你落下的。」：Instruction 上文模板；文本 `这把伞，[停顿 0.3 秒]上周你落下的。`；目标：语速 ~3.2 字/秒，两处停顿合并为一处 0.3s，句尾下沉。
**验收：** 句尾走向对；内部停顿 ≤1 处；人耳：温柔肯定、不像在问（L3）/ 像随口问、不像念稿（L1）。
**Kokoro 备选（CosyVoice 两轮还不对时）：** 女声 `zf_xiaoyi`（A-，最稳）或 `zf_xiaoni`（B+，亲切）；文本里用标点控停顿（`...` 拖尾 0.5–1s、`.` 硬停顿）；speed 0.9；每角色单独调用再拼合。

### 2.8 配音的通用工作法（写进流程，不要只记模板）

1. **先测声音，再定剧本**（mromidev 方法论）：先录/生成参考音，按实测语速反推台词字数，再定稿。中文对白按 3–3.5 字/秒算，英文按 3.7 词/秒算。
2. **一句一文件**：`s03-角色-01.wav`，逐句合成、逐句验音；混音前每句都要过 ASR + 能量 + F0 + 人耳四关。
3. **每句一个 Direction**：情境、语速、停顿、重音、句尾走向，五项写清再合成。不要一个 seed 管全片。
4. **同一句 2 个 take**：A 指令版；B 换参考录音版。选优，不硬凑。
5. **整片通听是最后一关**：逐句验完必须从头听到尾，像观众那样。单句都对、整片 AI 味，就是这关没过。
6. **留 retake log**：句 ID、哪里不对、改了什么。声音和脸一样会漂，log 就是连续性。

---

## 三、短片 Mega Prompt 全套结构

### 3.1 流水线总览（Animated Short Film 七阶段）

0 收集输入（必问 3 题：时长→镜数、语言、画幅）→ 1 角色设定表 → 2 故事圣经 STORY.md → 3 关键帧 → 4 Mega prompt → 5 生成视频 → 6 做 VO → 7 ffmpeg 成片。
**镜数公式：** 每 clip 约 10 秒，镜数 = 向上取整（时长 ÷ 10）。60 秒 → 6 镜；我们漫剧是 5 镜 60 秒（每镜约 12 秒，含对白），按实际分镜走，不硬套。
**三条硬规则：**
1. **STRICT ASPECT RATIO LOCK（严格画幅锁定）**，原文照录：
> **STRICT ASPECT RATIO LOCK:** The final output video MUST be **[16:9 landscape | 9:16 vertical — choose 1]**. All reference images — character sheets, context sheets, keyframes, first-frame and last-frame images — MUST share this exact aspect ratio. Reference images are not only style and character guides; they directly condition the output framing and composition. Any reference image with a mismatched aspect ratio MUST be regenerated or cropped to the locked ratio before use. NEVER mix aspect ratios within a single project.
2. **真实感规则（Luật realism）：** 每个小物理动作必须符合现实机制（例：点有玻璃罩的灯要"先打开玻璃门 → 把灯芯送进去 → 再关门"，绝不能写"隔着玻璃点火"）。检查 MOTION 里的每个动词："现实中会这样发生吗？"——与我们第 5 镜手机微信界面"太像 P 图"直接相关：MOTION 里要逐项写清透视、反光、状态栏、手指动作，不要只写"手机显示微信"。
3. **连续性规则（Luật continuity）：** Last frame of Scene N = first frame of Scene N+1（第 N 镜尾帧 = 第 N+1 镜首帧）。接缝无形。

### 3.2 全局锁（每镜开头原样粘贴）

```
[风格锁一行], [画幅: 9:16 vertical 720x1280 / 1080x1920].
STRICT ASPECT RATIO LOCK: the output MUST be exactly [9:16] — the same ratio locked in project intake. All attached references already share this ratio; never introduce a mismatched one.
<Character lock: 本镜出现角色的 frozen 描述，原样粘贴>
Keep every character exactly on-model with the attached sheets in all frames.
```
**Character lock 写法要点：** 写在 STORY.md 的 Characters (CANONICAL LOCK) 一节，**详细到能原样粘贴进 prompt 而不用改**；写法是"具体物品 + 颜色 + 材质/款式"逐项点名，拒绝笼统词。教训原话："'穿蓝衣服的男孩'会产出 8 个版本的蓝衣服；只有 'blue double-breasted keeper's jacket with gold buttons and gold trim, brown trousers, brown boots' 才能锁住"。
**参考图加载顺序（强制）：** 1. 本镜角色的 character sheet → 2. 首帧 keyframe → 3. 尾帧 keyframe，然后才是 prompt 文本。Sheet 永远排第一。

### 3.3 每镜正文固定 7 段

```
<Style lock>, [画幅].
FIRST FRAME: <首帧画面 = keyframe 首帧>
MOTION: <镜内动作，按时间顺序一步步写>
CAMERA: <运镜: push-in, orbit, aerial follow...>
LAST FRAME: match <keyframe 尾帧>
SOUND: <具体音效: 风声、脚步、火 crackle...>
MUSIC: <本镜音乐走向>
VO (warm narrator): "<STORY.md 里的 VO 句>"
```
**我们是对白驱动，不是单一旁白：** 把 VO 一段改成 per-character：`DIALOGUE (沈聿, low warm): "明晚还下雨。"` + `Direction: <每句声音指导>`，并给每角色一个 voice lock（见第二节）。风格词换成我们的写实向竖屏漫剧，不要照抄 2D Disney/Pixar。
**完整 mega prompt 实例（原片 Scene 1，全文照录）：**
> Soft 2D Disney/Pixar animation, 16:9. FIRST FRAME: wide aerial of the cliffside lantern city of Solmar at dusk, hundreds of warm glowing paper lanterns, one tall dark unlit tower (the Sky Spire), purple-orange sky. MOTION: slow cinematic push-in over the city; tiny figure of Milo (boy 10, messy brown hair, blue keeper's jacket with gold buttons) lights street lanterns one by one along a cobbled street; warm glow spreads. CAMERA: descend and drift toward Milo, ending on a low close-up as he looks up at the dark tower — a single golden spark drifts down toward his face. LAST FRAME: match K2. SOUND: evening breeze, distant bells, soft footsteps, lantern glass clinks. MUSIC: soft piano, faint music-box lullaby motif. VO (warm English narrator): "In the kingdom of Solmar, every light tells a story. But for ten years, the greatest light of all... stayed dark."

### 3.4 VO 脚本格式（VO_SCRIPT.md）

```markdown
## SCENE N — "<名>" (start–end)
*VO enters at X, ends before Y.*
**ZH:** <中文台词>
**Direction:** <声音指导>
```
- 时间轴规则：VO 在镜子开始后约 1 秒进入，在镜子结束前约 2 秒收尾；每镜 1–2 句放开头，留白给画面、音效和音乐；**VO 总时长只覆盖全片约 50–60%**；情感高潮可以完全不要 VO，让 moment 自己"呼吸"。文本中的 `...`（省略号）= 停一拍（约 0.5 秒）。
- **VO 理念：VO 是"调味品，不是主菜"**——VO 是讲故事的人，不是朗读机器；每镜只 1–2 句放开头。
- 混音对位公式：镜 N（每镜 D 秒）→ VO 放在 offset = (N−1)×D + 1 秒；用 `adelay`（毫秒）+ `amix`；混音前先 ffprobe 查 clip 自带音频，雨声底子保留并 duck 到 VO 之下。
- 录音 Option A（TTS 小样）命令原文：`/opt/hatch/bin/tts speak --voice <voice-id> --language <en|vi> --output <project>/audio/vo_canhN.mp3 --text-stdin <<< "<câu VO>"`。
- mromidev 的补充规则：**先测声音，再定剧本**——先录/生成 `voice.wav`，再做逐词时间轴 `words.json`（任何带词级时间的 ASR），手工修正时间轴，**一切按 words.json 对位**；每个视觉反应落在它对应的词前 0–3 帧；剧本约 3.7 词/秒（英文），55–70 秒。节拍公式（Hook / Setting / Action / Snap / Deadpan double line / Explanation / Consequence / Callback twist）可作 60 秒结构的对照。

### 3.5 按《雨夜便利店》改写的完整示例（5 镜全套，可直接用）

**全局锁（5 镜共用，粘贴在每镜开头）：**
> Warm realistic vertical manhua, 9:16 vertical 1080x1920, warm tungsten convenience-store light vs cold blue rainy night, 35mm, shallow depth of field, muted teal-orange grade, soft film grain, no text, no watermark.
> STRICT ASPECT RATIO LOCK: the output MUST be exactly 9:16 vertical. All attached references already share this ratio; never introduce a mismatched one.
> Character lock — LIN WAN (24, female convenience-store night clerk): black shoulder-length bob, red hair clip on the left, cream knit sweater, blue jeans. Character lock — SHEN YU (27, male architect): dark grey overcoat, black-framed glasses, short dark hair, tall and lean.
> Keep every character exactly on-model with the attached sheets in all frames.
> 负面块：morphing faces, extra fingers, distorted hands, gibberish text, watermark, camera shake, plastic skin, changing clothes, changing hairstyle.

**Scene 1 — 推门（0–3s，钩子）**
> FIRST FRAME: close-up of a rain-streaked glass door at night, warm light spilling from inside, a tall man in a dark grey overcoat pushing the door open, rain dripping from his shoulders.
> MOTION: 0–1s: Shen Yu pushes the glass door open with one hand, rainwater dripping from his coat; 1–3s: he steps inside, water drops falling from his hair, Lin Wan behind the counter looks up, their eyes meet.
> CAMERA: close-up, slow push in, 35mm, shallow depth of field.
> LAST FRAME: match K2 (two-shot, eye contact across the counter).
> SOUND: rain on glass, door bell ding, wet footsteps.
> MUSIC: soft piano enters, low.
> DIALOGUE (Lin Wan, light smile, casual): "你又没带伞？" Direction: 随口一问，句尾上扬。

**Scene 2 — 挑伞（3–15s）**
> FIRST FRAME: medium shot of Shen Yu in front of the umbrella shelf, back to camera, Lin Wan watching him from behind the counter.
> MOTION: 0–6s: Shen Yu browses the umbrella shelf, hand hovering over the handles, picks one up and turns it over; 6–12s: camera slowly pushes in as Lin Wan leans on the counter, watching him with a small smile.
> CAMERA: medium shot, slow push in, 35mm.
> LAST FRAME: match K3 (Shen Yu holding the umbrella, half-turned toward Lin Wan).
> SOUND: rain on the awning outside, soft footsteps on tile, umbrella fabric rustle.
> MUSIC: piano continues, warm.
> DIALOGUE (Shen Yu, low warm, a little shy smile): "第三次了，每次下雨都来你这儿。" Direction: 低、慢、带一点不好意思的笑；逗号停顿 0.4s。

**Scene 3 — 递伞（15–30s，信物）**
> FIRST FRAME: close-up of Lin Wan's hand holding out an umbrella across the counter, a red cord on the umbrella handle.
> MOTION: 0–5s: Lin Wan extends the umbrella toward Shen Yu; 5–10s: their fingertips touch briefly on the handle; 10–15s: extreme close-up of the red cord on the handle, rain sound swelling outside.
> CAMERA: close-up to extreme close-up, slow push in, 85mm, shallow depth of field.
> LAST FRAME: match K4 (red cord in sharp focus, hands soft in background).
> SOUND: rain steady, a soft thud as the umbrella is set down.
> MUSIC: piano, one warm chord holds.
> DIALOGUE (Lin Wan, warm and certain): "这把伞，上周你落下的。" Direction: 温柔肯定，句尾下沉；停顿一处 0.3s。

**Scene 4 — 回望（30–50s）**
> FIRST FRAME: over-the-shoulder shot from inside the store, Shen Yu under an umbrella at the doorway, rain falling outside.
> MOTION: 0–8s: Shen Yu walks out into the rain with the umbrella, back to camera; 8–14s: he stops, turns around ~180° to face the store, gazes back for 4 seconds, rain streaking past him; 14–20s: Lin Wan in the foreground, softly lit, watching him.
> CAMERA: over-the-shoulder to medium shot, slow push in, 35mm.
> LAST FRAME: match K5 (Shen Yu facing the store through the rain, Lin Wan in foreground).
> SOUND: rain louder outside, umbrella fabric, distant thunder (very low).
> MUSIC: piano fades to a single note.
> DIALOGUE (Shen Yu, low and calm, quietly hopeful): "明晚还下雨。" Direction: 低、稳、克制，句尾沉下去；"还"读 hái。

**Scene 5 — 手机（50–60s，收尾 + 悬念）**
> FIRST FRAME: close-up of a phone on the counter, screen lighting up in the dim store, Lin Wan's hand reaching toward it.
> MOTION: 0–3s: the phone screen lights up with a real WeChat chat — status bar with real time and battery, chat history visible, a new message bubble slides in from below with a soft pop; 3–7s: Lin Wan picks up the phone, thumb hovering over the message, her eyes widening slightly; 7–10s: cut to black title card.
> CAMERA: close-up, locked off, then a very slow push in, 50mm, shallow depth of field.
> LAST FRAME: match K6 (phone in hand, message fully visible, then black card).
> SOUND: message notification ding at 51.5s, rain soft under it.
> MUSIC: piano resolves, then silence for the title card.
> DIALOGUE (Shen Yu, hesitant and tender, single take): "伞你留着，人能不能留下？" Direction: 前半句稳，逗号后停半拍，后半句放慢放轻，"能不能"带犹豫，"留下？"真实上扬。
> TITLE CARD: 大字"下集：她回了什么？" + 底部小灰字"配音由 AI 生成"。
> **真实感备注（第 5 镜教训）：** 手机屏不要只写"显示微信"——要写透视（屏幕按手机角度变形）、反光（屏幕反光 + 指纹微光）、状态栏（真实时间/电量/信号）、动态（气泡从下方滑入 + 0.3s 淡入、"对方正在输入..."）、手指（拇指悬停、轻触）。贴图贴合要逐像素对齐，贴歪 20px 就会露空白屏、一眼假。

---

## 四、现成可用的提示词：三部样片 + 塔猴试稿

> 用法：每部先抄"全局锁"贴进每镜，再按镜抄 video prompt 和 voice prompt。角色 frozen 描述和风格锁不要改写。

### 4.1 样片 1《雨夜便利店》（甜宠，60 秒，5 镜）— 见第三节 3.5 全套

全局锁、5 镜 mega prompt、每句配音 Direction 都在 3.5 节，直接用。补充每镜的 I2V 短版（已有首帧图时用，动作版）：
- 镜 1：`From this still moment, motion begins: Shen Yu pushes the glass door open with one hand (0–1s), steps inside as rainwater drips from his coat, Lin Wan looks up from behind the counter (1–3s). Camera: slow push in. Preserve: both faces and outfits exactly as in the anchor frame. Avoid: morphing faces, extra fingers, camera shake.`
- 镜 2：`From this still moment, motion begins: Shen Yu browses the umbrella shelf, hand hovering over the handles (0–6s), picks one up and turns it over as the camera slowly pushes in (6–12s). Preserve: his grey overcoat and glasses exactly as in the anchor frame. Avoid: morphing faces, warping background.`
- 镜 3：`From this still moment, motion begins: Lin Wan extends the umbrella across the counter (0–5s), their fingertips touch briefly on the handle (5–10s), then the red cord on the handle comes into sharp focus (10–15s). Camera: slow push in to extreme close-up. Preserve: the red cord and her cream sweater exactly as in the anchor frame. Avoid: extra fingers, distorted hands.`
- 镜 4：`From this still moment, motion begins: Shen Yu walks out into the rain with the umbrella, back to camera (0–8s), stops and turns around ~180° to face the store, gazing back for 4 seconds (8–14s). Camera: slow push in. Preserve: his grey overcoat exactly as in the anchor frame; rain direction consistent. Avoid: sliding feet, warping background.`
- 镜 5：`From this still moment, motion begins: the phone screen lights up, a new WeChat message bubble slides in from below (0–3s), Lin Wan picks up the phone, thumb hovering over the message (3–7s). Camera: locked off, then a very slow push in. Preserve: the chat UI exactly as composited — status bar, history, bubble position; screen glare and fingerprints stay. Avoid: gibberish text, morphing, camera shake.`
配音：第二节 2.6 / 2.7 的逐句模板（L1–L5）；混音沿用 v3r2 流程（adelay 对位 + 两遍 loudnorm，目标 −16 ± 1 LUFS）。

### 4.2 样片 2《值夜班的第一条规则》（悬疑，60 秒，5 镜）

**全局锁：**
> Cold realistic vertical manhua, 9:16 vertical 1080x1920, cold desaturated blue-black, single warm flashlight beam as only practical light, hard shadows, deep blacks, low-key horror, 35mm, shallow depth of field, muted cold grade, no text, no watermark.
> STRICT ASPECT RATIO LOCK: the output MUST be exactly 9:16 vertical. All attached references already share this ratio; never introduce a mismatched one.
> Character lock — LIN XIU (28, male museum night guard): navy blue uniform, flashlight in right hand (signature prop), short dark hair, tall and lean, tired eyes.
> Keep every character exactly on-model with the attached sheets in all frames.
> 负面块：morphing faces, extra fingers, distorted hands, gibberish text, watermark, camera shake, plastic skin, changing clothes, changing hairstyle.
**镜 1（0–3s，钩子，大特写）：**
> FIRST FRAME: extreme close-up of a bronze statue's face in the dark, a flashlight beam sweeping across it. MOTION: 0–3s: the beam sweeps left to right; the statue's eyes shift almost imperceptibly, a blink that should not be there. CAMERA: extreme close-up, locked off. LAST FRAME: match K2 (beam frozen on the eyes). SOUND: heartbeat, slow and loud; then silence. MUSIC: low-frequency drone enters. TITLE: 大字"规则一：不要数展柜。"（后期叠加，不靠模型渲染文字）。
**镜 2（3–15s，巡逻，远景→中景）：**
> FIRST FRAME: wide shot of the museum hall at night, a row of bronze display cases, one small flashlight beam moving through the dark. MOTION: 0–6s: Lin Xiu patrols down the hall, footsteps echoing; 6–12s: camera tracks alongside him at waist height, the beam sweeping each case as he passes. CAMERA: wide to medium, slow tracking shot. LAST FRAME: match K3. SOUND: footsteps echoing, distant hum. MUSIC: drone continues, low. VO (Lin Xiu, inner monologue, low and tired): "日薪一万的工作，第一晚就出事了。" Direction: 低、疲惫、压低声音，像自言自语。
**镜 3（15–35s，发现，近景）：**
> FIRST FRAME: medium close-up of Lin Xiu counting display cases, flashlight beam on the brass plaques. MOTION: 0–8s: he counts slowly, finger moving from plaque to plaque; 8–14s: he stops, frowns, counts again, his hand trembling slightly; 14–20s: slow push in on his face as he realizes the count is wrong. CAMERA: medium close-up, slow push in, 35mm. LAST FRAME: match K4 (his face, eyes wide). SOUND: low-frequency electronic tone rising; his breathing. MUSIC: drone swells. DIALOGUE (Lin Xiu, barely a whisper): "……十三。" Direction: 压低声音，拖长，带恐惧；"十三"两个字中间停 0.5s。
**镜 4（35–50s，古镜，特写）：**
> FIRST FRAME: close-up of the 13th display case, an ancient bronze mirror inside, cold light from the case. MOTION: 0–6s: Lin Xiu leans in, flashlight beam on the mirror; 6–10s: the mirror's reflection is not him — it shows a man in ancient official robes, same face, staring back; 10–15s: the reflection raises a hand. CAMERA: close-up, locked off, then a very slow push in. LAST FRAME: match K5 (the robed reflection, hand raised). SOUND: all sound cuts out at the reveal (1 second of silence). MUSIC: stops dead. VO: 无（静默本身就是设计）。
**镜 5（50–60s，收尾，大特写 + 黑屏大字）：**
> FIRST FRAME: extreme close-up of the mirror, the robed man's lips beginning to move in sync with Lin Xiu's. MOTION: 0–4s: the mirror figure speaks, lips moving in sync; 4–6s: cut to black. CAMERA: extreme close-up, locked off. LAST FRAME: black title card. SOUND: silence, then one low note. DIALOGUE (mirror figure, same voice as Lin Xiu, flat and calm): "你终于来了。" Direction: 平、冷、和林修同音色，像另一个自己。 TITLE: 大字"下集：镜子里的人是谁？"
**配音模板（林修，男，低、疲惫、压抑）：**
> CosyVoice 3 instruction: `speak slowly and quietly, low tired voice, restrained, like talking to yourself in the dark. 请用尽可能慢地语速说一句话。`
> 参考录音：一段"低、慢、气声重、每句后有停顿"的男声；Kokoro 备选 `zm_yunxia`（Calm, steady）。
> 旁白与对白分开录：内心旁白（镜 2）一档，压低的对白（镜 3、镜 5）一档，不要混用同一次合成。

### 4.3 样片 3《巷口那家不存在的面馆》（玄幻，60 秒，5 镜）

**全局锁：**
> Warm fantasy vertical manhua, 9:16 vertical 1080x1920, warm lantern glow vs cold foggy blue night, soft diffused light, muted warm grade, mist, cinematic, 35mm, shallow depth of field, no text, no watermark.
> STRICT ASPECT RATIO LOCK: the output MUST be exactly 9:16 vertical. All attached references already share this ratio; never introduce a mismatched one.
> Character lock — A NUO (19, female delivery rider): yellow helmet, yellow rider jacket, ponytail, young and quick. Character lock — MR. BAI (appears 30, male, white Tang suit, silver hair, only appears on foggy nights; signature: fog).
> Keep every character exactly on-model with the attached sheets in all frames.
> 负面块：morphing faces, extra fingers, distorted hands, gibberish text, watermark, camera shake, plastic skin, changing clothes, changing hairstyle.
**镜 1（0–3s，远景，钩子）：**
> FIRST FRAME: wide shot of a deep old-town alley at night, a noodle shop glowing with warm lanterns at the far end, sign "山神面馆" (sign text composited in post, not model-generated). MOTION: 0–3s: fog drifts slowly through the alley, the lantern light flickers gently. CAMERA: wide, locked off. LAST FRAME: match K2. SOUND: wind, distant night sounds. MUSIC: guzheng, sparse and hollow. VO (narrator, calm): "这条巷子，没有这家店。" Direction: 平、冷、陈述句句尾下沉。
**镜 2（3–15s，中景）：**
> FIRST FRAME: medium shot of A Nuo pushing her e-bike through the alley, stopping as she smells the noodles. MOTION: 0–6s: she pushes the e-bike forward, slows, turns her head toward the shop; 6–12s: she sniffs the air, eyebrows lifting, and calls out. CAMERA: medium, slow tracking alongside. LAST FRAME: match K3 (her face turned toward the shop). SOUND: e-bike wheels on stone, wind. MUSIC: guzheng continues. DIALOGUE (A Nuo, bright, surprised): "老板，来碗面……老板？" Direction: 明亮、年轻，"……"处停 0.5s，第二声"老板"带疑惑上扬。
**镜 3（15–35s，核心奇幻瞬间，近景→特写）：**
> FIRST FRAME: close-up of Mr. Bai in white Tang suit carrying a bowl of noodles out, steam rising. MOTION: 0–8s: he sets the bowl down; the steam rises slowly and gathers, condensing into the shape of a small white fox (first frame = steam rising, last frame = steam-fox formed; prompt only the gathering, not the fox's anatomy); 8–15s: the steam-fox turns its head, tail flicking once. CAMERA: close-up to extreme close-up, slow push in, 85mm. LAST FRAME: match K4 (steam-fox fully formed). SOUND: wind + one fox cry at the transformation. MUSIC: guzheng swells. DIALOGUE (Mr. Bai, calm, otherworldly, slow): "这碗面，只卖给今晚会死的人。" Direction: 平、慢、每个字都稳，像陈述天气。
> **写法要点（motion-study）：** 雾气类"环境运动"最稳，用首尾帧——首帧=碗上面雾升腾，尾帧=雾气凝成小白狐形状，提示词只写"雾气缓慢聚拢、凝成狐狸形状"，不要写狐狸的五官和四肢。
**镜 4（35–50s，特写，定格感）：**
> FIRST FRAME: close-up of A Nuo's chopsticks frozen mid-air over the bowl, the alley window behind her. MOTION: 0–8s: her chopsticks stop; outside the window, the headlights of an out-of-control truck grow from distant dots to bright spots (light movement only, no crash); 8–15s: her eyes widen, the chopsticks trembling slightly. CAMERA: close-up, locked off. LAST FRAME: match K5. SOUND: wind stops; a low truck rumble far away. MUSIC: holds one note. DIALOGUE (Mr. Bai, calm): "吃完，就不用还了。" Direction: 平、轻、像说一件小事。
> **写法要点：** 不要生成高速撞车（物理与重心是模型短期吃不掉的），用"定格感"处理——筷子停在半空 + 窗外车灯光斑由远及近移动，靠光斑移动暗示速度。
**镜 5（50–60s，大特写 + 黑屏大字）：**
> FIRST FRAME: extreme close-up of A Nuo looking up, her pupils reflecting a tiny mountain-god statue. MOTION: 0–4s: her pupils slowly reflect the statue's shape; 4–6s: cut to black. CAMERA: extreme close-up, locked off. LAST FRAME: black title card. SOUND: one fox cry, then silence. MUSIC: stops dead. TITLE: 大字"下集：她吃了那碗面吗？"
**配音模板：**
- 阿糯（女，19 岁，明亮、年轻、快）：CosyVoice 3 instruction: `Please say a sentence in a bright young voice, quick and natural, like a delivery rider in a hurry.` 参考录音：轻、快、像说话；Kokoro 备选 `zf_xiaobei`（Young, energetic）。
- 白先生（男，银发、超然、慢）：CosyVoice 3 instruction: `speak very slowly and calmly, low and even, like stating the weather. 请用尽可能慢地语速说一句话。` 参考录音：平、慢、每个字都稳；Kokoro 备选 `zm_yunxia`（Calm, steady）。
- 白先生出场规律：雾气先动、人物后动——雾气从巷口缓慢漫进来，白先生在雾中缓步走出。

### 4.4 塔猴试稿（英文广告，30 秒，8 镜，720P）

商单 224621406661832709；tummy routine 儿童腹部按摩油 + 肚脐贴；Pixar/3D 漫风，9:16 竖屏 720P，30 秒，英文旁白约 60 词（115–125 WPM），打 DEMO 水印，截止 2026-12-07 11:00。
**全局锁（全片统一，见 refs README）：**
> `Pixar-style 3D animation, soft warm lighting, gentle rounded shapes, warm cream and peach palette, cozy home kitchen, shallow depth of field, high detail, family-friendly commercial`
> 配色：暖米白底 `#F7F1E6` / 桃粉 `#F2B8A0` / 鼠尾草绿（妈妈上衣）`#9DB89A` / 男孩浅蓝短裤 `#8FB8D8` / 外星人薄荷绿 `#A8E6C9` / 琥珀瓶身 `#8A5A2B`。
> 角色锁——BOY（6, round face, big brown eyes, short brown hair, light skin; cream short-sleeve T-shirt + light blue shorts + white socks, never changes; ~3.5 heads tall, Q-style Pixar child）；MOM（big brown eyes, dark brown hair in a low bun, light skin, faint freckles; sage green short-sleeve shirt + dark blue jeans, never changes）；ALIEN（mint-green skin, big black oval eyes, two antennae with round tips, small; appears exactly 3 times — shot 01 peeking, shot 02 waving with a small round mirror, shot 08 waving goodbye; no scanning/diagnostic actions, holds no instruments）。
> 产品锚点（一条都不能改）：按摩油 = 琥珀玻璃瓶 + 黑色罗纹滴管头 + 黑色胶头，标签米白底 `tummy♥ routine` 黑色粗体小写 + 小红心；贴片 = 白色花朵形无纺布（8 瓣圆角）+ 中央黑色圆形药芯 + 白色圆环；**产品镜头一律以真实照片当首帧，产品上的文字和数字全部后期叠加**。
**每镜提示词（Veo 主镜用图生视频 + 首帧图；静态镜用可灵/即梦/海螺免费版；镜 02/04 后期合成）：**
- 镜 01（0–3s，HOOK）：首帧 `boy-frown.png` + `alien-peek.png`。`From this still moment, motion begins: the boy clutches his belly, his tummy puffing slightly like a small balloon under his shirt (0–2s), pale yellow bubbles rising from his collar as the little mint-green alien peeks around the table corner (2–3s). Camera: medium shot, slow push in. Preserve: the boy's cream T-shirt and light blue shorts exactly as in the anchor frame; the alien only peeks, no instruments. Avoid: morphing faces, extra fingers, gibberish text. VO (warm, playful): "Big feelings? Maybe it's a little tummy trouble!"`
- 镜 02（3–6s，痛点）：首帧 `alien-peek.png`。`From this still moment, motion begins: the alien tilts its head and waves, holding a small round mirror toward the bubbles (0–2s); the bubbles grow larger in the mirror, then gently fade away (2–3s). Camera: medium close-up, locked off. Preserve: the mirror is a small round mirror, NOT a scanner; the alien makes no diagnostic gesture. Avoid: morphing, extra limbs. VO (warm): "Those bubbles can make little tummies uncomfortable."`
- 镜 03（6–10s，产品登场）：首帧 `mom-front.png`。`From this still moment, motion begins: Mom places the amber glass bottle with black dropper cap on the table and turns it gently toward the camera (0–4s). Camera: close-up, slow push in, 50mm. Preserve: bottle geometry and label exactly as in the reference photo; no model-generated text. Avoid: gibberish text, distorted logos. VO (warm, clear): "Meet Tummy Routine, a gentle five-minute massage."`
- 镜 04（10–15s，机理）：后期合成（图标旋转汇聚，少烧生成额度）。`Three cartoon icons — ginger, fennel seed, chamomile — rotate and gather above the bottle, then drop in with a soft golden glow. Camera: locked off. VO (warm): "Made with ginger, fennel seed, and chamomile."`
- 镜 05（15–20s，效果/使用）：首帧 `mom-side.png` + `boy-smile.png`。`From this still moment, motion begins: Mom massages the boy's belly gently in slow clockwise circles over his clothes (0–5s); his shoulders relax and he smiles as the bubbles at the frame edge slowly fade (5–8s). Camera: medium shot, locked off. Preserve: her hand stays outside the clothing at all times; no bare-belly close-up. Avoid: extra fingers, morphing. VO (warm, calm): "Just five gentle minutes a day."`
- 镜 06（20–24s，产品组合）：首帧 `product-combo.png`（实拍拼贴）。`From this still moment, motion begins: the camera slowly pushes in as the flower-shaped patches lift slightly off the cream background. Camera: close-up, slow push in. Preserve: bottle and patches exactly as in the reference photo; no model-generated text. Avoid: gibberish text, warping. VO (warm): "Comes with 16 tummy patches."`
- 镜 07（24–27s，CTA 前置）：首帧 `mom-front.png`。`From this still moment, motion begins: Mom points at the tablet showing "free 5-minute massage guide" while the boy gestures beside her. Camera: medium shot, locked off. Preserve: tablet screen text composited in post. Avoid: gibberish text. VO (warm): "Get a free massage guide and a 30-day trial."`
- 镜 08（27–30s，最终 CTA）：首帧 `alien-wave.png`。`From this still moment, motion begins: the product sits centered, the red heart logo lighting up, the little alien waving in the corner (0–3s). Camera: locked off. Preserve: product exactly as in the reference photo. Avoid: gibberish text. VO (warm, bright): "Make tummy care a routine. Try it today!"`
**英文旁白汇总（约 60 词，115–125 WPM）：** 1. Big feelings? Maybe it's a little tummy trouble! 2. Those bubbles can make little tummies uncomfortable. 3. Meet Tummy Routine, a gentle five-minute massage. 4. Made with ginger, fennel seed, and chamomile. 5. Just five gentle minutes a day. 6. Comes with 16 tummy patches. 7. Get a free massage guide and a 30-day trial. 8. Make tummy care a routine. Try it today!
**配音提示词（英文 VO，Edge-TTS 小样 / ElevenLabs 对照）：** Edge-TTS `en-US-AvaNeural`（女，温暖）或 `en-US-AndrewNeural`（男），rate +5%～+10%；ElevenLabs 对照写法：`[warm] Meet Tummy Routine, a gentle five-minute massage.` / `[warm] [hesitant] Those bubbles can make little tummies uncomfortable.`（ElevenLabs 付费，只作对照；交付用 Edge-TTS 小样先听，定稿按客户要求走）。
**合规红线（旁白和字幕里一个字都不能出现）：** `cure / treat / heal / help digestion / pills / bedtime / 2.75x / risk-free`；不写"治愈/治疗/改善便秘/胀气"；痛点只用 `uncomfortable` 这类感受词；"仅天然成分、零激素"、"2.75 倍吸收率"、"低温低压萃取"一律不进旁白（无证据支撑）。DEMO 水印保留。
**执行分配（见试稿脚本）：** 动态主镜优先 Veo（镜 01/05/08）；静态或简单运动镜（03/06/07）用可灵/即梦/海螺免费版；镜 02/04 后期合成。镜 05 只做中景，手掌始终在衣服外。

---

## 五、还没学透的缺口（诚实写下来，下次研究补）

1. **没找到任何一部热门中文竖屏漫剧公开自己的 CosyVoice 3 speaker prompt / 参考音频。** 热门片要么真人、要么 Seedance/Kling 原生音频、要么 ElevenLabs 付费。我们的配音提示词是按官方指令清单 + 实测诊断拼出来的，不是抄某部爆款的私藏 prompt——这套方法要靠 v3r3 的实测结果验证，验证完再回头修订本手册。
2. **Veo 中文屏内文字不可靠**：第 5 镜手机屏的中文微信界面不能靠 Veo 生成（常写错字），只能后期合成 + 真实感规则（透视、反光、状态栏、动态）硬做。v3seg5-fixed.mp4 已验证：正常距离像真机，定格 2 倍放大仍能看出手绘 UI。
3. **mromidev 的渲染栈没装**：只取了方法论三条（8 节拍、"先测声音再定剧本"、逐词时间轴 + 逐帧质检），Remotion + three.js 渲染栈（单次打包约 1.3 GB）没装；它的画风是扁平豆头卡通，与漫剧审美冲突，只取方法，不取画风。
4. **Edge-TTS 的 8 个 zh-CN 音色是 README 称的**，本次复核时列表命令未返回结果，未再核实；用之前先跑 `--list-voices` 核对。
5. **Kokoro 全套 8 个有名音色本地只有 2 个文件**（zf_001、zm_009），`zm_yunyang` / `zf_xiaoyi` 等需下载后逐个试听再定。
6. **参考片单里的原片没人亲耳听过**：配音学习笔记里的声音分析全部来自文字推断，已逐部标注//。本手册的配音模板以 CosyVoice 官方文档 + 我们自己的实测数据为准，参考片只提供方向，不提供参数。
7. **X 上的短片提示词帖子还没系统读过**：本次只读了 GitHub 合集与教程站，X 帖（@67bruh67 合集、@0xjackkk 等）里的提示词写法还没逐条抠过，下次补。

## 六、来源清单

- `~/workspace/custom-skills/universal-video-skills/`（video-prompt-craft、cinematic-direction、character-consistency、dialogue-and-audio、story-and-shots、model-adapters）
- `~/workspace/custom-skills/muse-video-skill/`（SKILL.md、references/model-compiler.md）
- `~/workspace/custom-skills/ecommerce-video-skills/`（ai-voiceover-edge-tts、ffmpeg-auto-assemble）
- `~/workspace/custom-skills/animated-short-film/`（SKILL.md、references/01–08）
- mromidev/claude-animated-shorts SKILL.md（通过 alyn.dev 镜像读全文，https://alyn.dev/skills/cartoon-3d-short）
- `~/workspace/goals/make-fun-earnings/briefs/ai-shorts-voice-study.md`（第三节现成提示词原样抄录）
- `~/workspace/goals/make-fun-earnings/briefs/manhua-aesthetics-study.md`（三部样片大纲）、`short-drama-motion-study.md`（动作规律）、`~/workspace/goals/make-fun-earnings/tahou-order-1/trial-script-final.md` + `refs/README.md`
- jnMetaCode/ai-shortfilm-prompts（GitHub，5 段式结构、21 体裁模板、单句 magic prompt，https://github.com/jnMetaCode/ai-shortfilm-prompts）
- dev.to 六段式公式（https://dev.to/setposboy_ea00c0eb450cf3e/how-to-write-prompts-for-ai-video-models-a-six-part-formula-seedance-kling-veo-57e9）
- editlogic.io 七段式 brief（https://editlogic.io/how-to-write-text-to-video-prompts/）
- soundverse.ai 提示词技巧汇总（https://www.soundverse.ai/blog/article/prompt-engineering-techniques-ai-video）
- imagineVid/Awesome-muse-video-prompts-and-skills（本地 `~/workspace/custom-skills/Awesome-muse-video-prompts/`，只读了 README 开头）
