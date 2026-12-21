# English localization · glossary and style

This file is the single source of truth for names, terms, and voice in the
English translation. Translators: read it before touching a `tl/english` file.

## Title

- 黑鸟岛：筛子 → **Blackbird Island: The Sieve**
- 黑鸟岛 → **Blackbird Island**
- 黑岛证词 → **Testimony of Black Island** (the cover is missing the word
  "Blackbird"; the missing 鸟 is a missing *word* in English, not a character)
- 手稿 → manuscript
- 卷宗 → dossier
- 附录 → appendix

## People

Use pinyin, family name last in English order? No: keep the Chinese order in
full-name form on first mention, then use the given name or surname as the
Chinese does. The game's name plates show the full Chinese name; English uses:

| 中文 | English |
| --- | --- |
| 沈南舟 | Shen Nanzhou |
| 陈默 | Chen Mo |
| 王剑 | Wang Jian |
| 周亦安 | Zhou Yi'an |
| 林晚 | Lin Wan |
| 苏蔓 | Su Man |
| 方廷 | Fang Ting |
| 赵寒 | Zhao Han |
| 顾言笙 | Gu Yansheng |
| 陈建国 | Chen Jianguo |
| 陈砚 | Chen Yan |
| 林建国 | Lin Jianguo |
| 黑鸟 | Blackbird |

Address forms: 沈先生 → Mr. Shen; 王医生 → Dr. Wang; 林法医 → Dr. Lin /
Forensic examiner Lin; 陈先生 → Mr. Chen; 周教授 → Professor Zhou.

## Places and institutions

- 临东海大桥 → **Lingdonghai Bridge**
- 临东海事件 → **the Lingdonghai incident**
- 临海市 → **Linhai City**
- 望海路十七号 → **No. 17 Wanghai Road**
- 舟山港 → **Zhoushan Harbour**
- 杭州 → **Hangzhou**
- 市档案馆 → **the Municipal Archives**
- 东翼 / 西翼 → **the East Wing / the West Wing**
- 八仙桌 → **the Eight Immortals table** (first mention: "the Eight
  Immortals table, the square table that seats eight"); afterwards "the table"
- 大厅 → **the great hall**
- 书房 → **the study**

## Terms

- 守望者 → **the Watchers**
- 位置 C → **Position C**
- 旁观/记录人 → recorder
- 复核人 → review signatory
- 封装人 → sealing signatory
- 立牌 → **memorial plaque** (the Watchers' plaques)
- 绣标 → embroidered badge
- 尸斑 → lividity
- 尸僵 → rigor mortis
- 初稿 / 终稿 → the preliminary report / the final report
- 偏好/席次 → seat number ("third seat")
- 对质 → **the confrontation**
- 反驳 → **rebut** (button text "REBUT")
- 沉默 → **silence**
- 批注 → **annotation**
- 涂黑条 → redaction bar
- 角章 → corner stamp
- 装订孔 → binding hole
- 红头栏 → letterhead
- 牛皮纸 → kraft paper / manila envelope
- 手稿页 / 页 → page
- 二〇〇九年 → 2009

## Numbers and dates

Convert Chinese numerals to Arabic in English:

- 二〇〇九年十一月十七日 → **November 17, 2009**
- 二〇一九年 → 2019
- 二〇二五年 → 2025
- 十点四十七分 → 10:47 p.m. (or "10:47" when the context is clear)
- 九点到十点 → between nine and ten
- 第十二米 → twelve metres

Use numerals for all counts and times.

## Voice

- **Chen Mo (narrator / 我):** first person, clipped, unwilling to explain
  himself. Short sentences. He notices objects before feelings. Do not smooth
  him into a fluent essayist; his uncertainty is the book.
- **Shen Nanzhou:** formal, unhurried, evasive. He answers with a question or
  a proverb when cornered. No exclamation marks.
- **Gu Yansheng (2025 notes):** precise, archival, pencilled. She writes as
  someone compiling a record, not as a detective performing.
- **Wang Jian:** defensive, blunt, keeps returning to his own authority.
- **Su Man:** fast, interrogative, a reporter's sentence order (question,
  then evidence).
- **Lin Wan:** flat clinical statements. Numbers and findings, no adjectives.
- **Zhou Yi'an:** probing, polite, asks a question where a statement would do.
- **Fang Ting:** conditional lawyer's syntax: "If ... then ...". He qualifies
  before he asserts.
- **Zhao Han:** short, hard, stops mid-sentence.

## Rules

1. Do not add, explain, or remove anything. The Chinese ambiguity must survive.
2. Preserve `[variable]` interpolation and `{tag}` markup exactly.
3. Keep the block structure of the `tl` file: do not add or delete
   `translate english <id>:` blocks, and do not change the character tags.
4. Prefer concise English that fits a 1300px page at 34px. Trim redundancy,
   not meaning. If a line cannot fit, note it in a comment; do not silently
   shorten a plot fact.
2. Use typographic quotes “ ” and the em dash — in prose.
5. Chinese chapter names stay Chinese as internal keys. Translate them only at
   display time, never in `BB_CH_ORDER` or in `bb_ch_num`'s input.
6. Names on stamps and in hand-written notes may stay Chinese; the stamp art
   is a bitmap and is not being redrawn.
7. When uncertain about a plot-critical term, leave the Chinese in a comment
   and translate the sentence without naming it.
