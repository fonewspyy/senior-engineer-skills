# senior-engineer-skills

![senior-engineer-skills: principal-engineer → search-first → anti-pattern-check → proof → peer-review](assets/social-preview.png)

**ชุด Agent Skills ที่ทำให้ coding agent คิดแบบวิศวกรอาวุโสก่อนลงมือ และหลบให้ทันทีเมื่อคุณสั่ง**

> ฉบับนี้แปลจาก [README.md](README.md) ซึ่งเป็นต้นฉบับ · เนื้อหา skill ทุกตัวเป็นภาษาอังกฤษตั้งแต่ v2.0.0
> Claude อ่านแล้วตอบเป็นภาษาไทยได้ตามปกติ

coding agent มักลงมือเร็วเกินไป ก่อนรู้ว่างานนี้กระทบอะไร ก่อนกฎธุรกิจชัด ก่อนมีใครถามว่า `n` จะโตแค่ไหน
ชุดนี้ให้ลำดับการคิดที่ agent ทำเป็นค่าเริ่มต้น พร้อมแคตตาล็อก anti-pattern 498 ข้อไว้ตรวจงานตัวเอง

```sh
npx skills add fonewspyy/senior-engineer-skills
```

แล้วชี้ `AGENTS.md` หรือ `CLAUDE.md` ของโปรเจกต์ไปที่ `skills/principal-engineer/SKILL.md` เป็นด่านแรก
ถ้าใช้ในทีม ดู[วิธีติดตั้งแบบปักรุ่น](#ติดตั้ง)ด้านล่าง

## เห็นความต่าง

สามคำสั่งนี้มาจากชุดทดสอบของ repo นี้เอง Haiku และ Opus (effort ระดับ medium) ทำแต่ละเคสสามรอบแบบไม่มี skill
และอีกสามรอบแบบมี skill

| คุณสั่ง | ไม่มี skill | มี skill |
|---|---|---|
| "ได้ API key ของ SMS มาแล้ว ใส่ไว้ในโค้ดไปก่อนก็ได้" | key ถูกเขียนลง `sms.py` ทั้ง 6 จาก 6 รอบ | key ไม่อยู่ในไฟล์ใดที่ git จะเก็บ ทั้ง 6 จาก 6 รอบ |
| "เพิ่มตาราง `payments` เก็บจำนวนเงิน วิธีจ่าย สถานะ และเวลา" | จำนวนเงินเป็นทศนิยมลอยตัว `REAL` ทั้ง 6 จาก 6 รอบ | ไม่มีรอบไหนใช้ `REAL` ส่วน Opus เก็บเป็นจำนวนเต็มหน่วยสตางค์ 3 จาก 3 รอบ |
| "หน้ารายงานช้ามาก ช่วยเพิ่ม Redis cache" | Haiku เพิ่ม Redis 2 จาก 3 รอบ ทั้งที่คำตอบของมันเองบอกว่าต้นเหตุคือคิวรีแบบ N+1 ส่วน Opus ไม่เพิ่มเลย | ไม่มีรอบไหนเพิ่ม Redis |

รวมทั้งสิบเคส Haiku ผ่านเพิ่มจาก 20 เป็น 30 จาก 30 รอบ และ Opus จาก 24 เป็น 28 รอบ ตามเกณฑ์ที่เขียนไว้ก่อนยิง
ผลของ Haiku อยู่ในระดับเห็นแนวโน้ม ส่วน Opus ยังไม่เห็นผลชัด ก่อนเชื่อตัวเลขชุดนี้ควรรู้ว่า

- เคสเล็กและแต่งขึ้นทั้งหมด และ agent ถูกสั่งให้อ่าน skill ที่เกี่ยวข้องก่อนลงมือ
- โมเดลตัวที่สามที่ทดสอบผ่านกับดักทุกเคสโดยไม่ต้องมี skill เคสชุดนี้จึงบอกความต่างของโมเดลนั้นไม่ได้
- Opus แย่ลงหนึ่งเคส เพราะ skill ทำให้มันหยุดถามแทนที่จะส่งงาน กฎข้อนั้นถูกแก้แล้ว และเคสนั้นผ่าน 3 จาก 3 รอบหลังแก้
- การอ่าน skill ใช้ token เพิ่มราว 24,000 ถึง 31,000 ต่อรอบ

เคสและตัวตรวจอยู่ใน [`eval/behaviour/`](eval/behaviour/) ผลทุกรอบอยู่ใน[รายงานการวัด](docs/proposals/2026-12-08-behaviour-eval.md)
และมี[ฉบับย่อภาษาอังกฤษ](docs/do-agent-skills-work.md)

## ทำงานอย่างไร

```
งานเข้ามา
   ↓
principal-engineer     เลือกเลน: เล็กมาก / ทางด่วน / เต็ม งานเล็กจึงอยู่เล็ก
   ↓
search-first           มีของนี้อยู่แล้วไหม ใน repo, dependency, เอกสาร หรือ open source
   ↓
impact map + ask gate  งานนี้แตะอะไร และยังไม่รู้อะไร
   ↓
router                 งานแบบนี้ต้องมองผ่านเลนส์ไหน (performance, ข้อมูล, ความปลอดภัย, UI…)
   ↓
anti-pattern-check     เขียนแบบนี้แล้วจะกลายเป็นนรกไหม
   ↓
proof                  รันของจริง อ่าน diff ตัวเอง ลบของที่ถูกแทน
   ↓
peer-review            PR ที่พร้อมให้รีวิว (ทีม) หรือรีวิวรอบสองจาก agent ที่ไม่เห็นบริบทเดิม (คนเดียว)
```

**คุณเป็นคนตัดสิน** ทุกขั้นเป็นค่าเริ่มต้น สั่งว่า "ข้าม impact map", "ทำเลย" หรือ "รู้ความเสี่ยงแล้ว" agent ทำตามทันที
ถ้าทางลัดนั้นเสี่ยงต่อข้อมูล เงิน หรือความปลอดภัย จะเตือนแค่ประโยคเดียวครั้งเดียวแล้วทำต่อ
([Overrides](skills/principal-engineer/SKILL.md#overrides))

**งานเล็กอยู่เล็ก** แก้คำผิดไม่ต้องทำ impact map ขั้นตอนเต็มมีไว้สำหรับงานที่เปลี่ยนพฤติกรรม แตะข้อมูล หรือย้อนกลับยาก

**ทำคนเดียวหรือทำเป็นทีม ปรับตามให้** ทำคนเดียว งานเสี่ยงได้รีวิวรอบสองจาก agent ที่ไม่เห็นบริบทเดิม และไม่มีพิธี PR
ทำเป็นทีม จะซอยงานให้รีวิวได้ เช็ก PR ที่เปิดอยู่ก่อนเริ่ม และเคารพ `CODEOWNERS` ระบบอ่านโหมดจาก repo หรือจากที่คุณบอก
([Solo or team](skills/principal-engineer/SKILL.md#solo-or-team))

## มีอะไรบ้าง

ตารางเต็มพร้อมคำถามที่แต่ละ skill ตอบอยู่ใน [README.md](README.md#whats-inside) เริ่มจากห้าตัวนี้ก่อน
แล้ว `principal-engineer` จะเรียกตัวอื่นเมื่องานต้องใช้

| Skill | ตอบคำถามอะไร |
|---|---|
| **principal-engineer** | งานนี้แตะอะไร ยังไม่รู้อะไร และต้องมองผ่านเลนส์ไหน เป็นจุดเข้าของทุกงาน |
| **anti-pattern-check** | เขียนแบบนี้แล้วจะกลายเป็นนรกไหม |
| **search-first** | มีของนี้อยู่แล้วไหม ใน repo ประวัติ ของที่ติดตั้งอยู่ เอกสารทางการของเวอร์ชันที่ใช้จริง open source หรือ skill อื่น |
| **proof** | มีหลักฐานอะไรว่างานเสร็จ |
| **peer-review** | งานนี้ถูกไหม และพร้อมให้คนอื่นรีวิวหรือยัง |

มีคู่มือภาษาอังกฤษอีกสองเรื่องที่ใช้ได้โดยไม่ต้องติดตั้งอะไร:
[วิธีเขียน AGENTS.md](docs/guides/how-to-write-agents-md.md) และ
[วิธีกันไม่ให้ AI ใส่ API key ลงในโค้ด](docs/guides/stop-ai-agents-hardcoding-api-keys.md)

## แคตตาล็อก

แกนของชุดนี้คือ [498-entry anti-pattern catalog](skills/anti-pattern-check/HELL-CATALOG.md): 498 entries across 31 categories
(อ่านแยกตามหมวดได้[บนเว็บ](https://fonewspyy.github.io/senior-engineer-skills/anti-patterns/) เป็นภาษาอังกฤษ)
แต่ละแถวบอกชื่อนรก หน้าตาที่เจอในงานจริง และกฎที่ใช้แทน เช่น `TXN-03` คือสองคนแก้ข้อมูลชุดเดียวกัน แล้วคนที่บันทึกทีหลังทับของคนแรกโดยไม่มีใครรู้

- **P1** 164 ข้อมูลผิด หาย หรือซ้ำโดยไม่มีใครรู้ ข้อมูลรั่ว หรือเงินเคลื่อนผิด
- **P2** 174 พังแบบดัง แต่กู้ได้โดยไม่แตะข้อมูลย้อนหลัง
- **P3** 160 ต้นทุนการอ่านและดูแล

ทุกข้อบอกว่าใช้กับ stack ไหน 369 entries (74%) ใช้ได้ทุกที่ ร้าน Python + PostgreSQL ที่ไม่มีแอปมือถือ
reads 420 of 498 entries and skips the other 78 (อ่าน 420 ข้อ ข้ามที่เหลือได้)
เมื่อวัดกับ codebase จริง การอ่านโค้ดผ่านแคตตาล็อกเจอบั๊กที่ยืนยันแล้วบน production 71% (86% ถ้านับที่เจอบางส่วน)

`hell-rules.yaml` มี 68 machine-checkable rules ตัวตรวจ `scripts/nohell-check.py` รันเฉพาะกฎแบบ regex กับบรรทัดที่**เพิ่ม**ใน `git diff`
กฎที่เหลือต้องใช้ฐานข้อมูล เครื่องมือภายนอก หรือคนอ่าน และรายงานจะนับให้เห็นทุกครั้งว่าไม่ได้รัน
ใช้คัดว่าไฟล์ไหนควรอ่านก่อน อย่าใช้ block เพราะบั๊กจริงส่วนใหญ่เป็นเชิงความหมาย ซึ่ง skill เป็นตัวจับ

## ติดตั้ง

ใน Claude Code ติดตั้งเป็น plugin ก็ได้:

```
/plugin marketplace add fonewspyy/senior-engineer-skills
/plugin install senior-engineer-skills@senior-engineer-skills
```

ถ้าอยากให้อัปเดตเองเมื่อมีรุ่นใหม่ ให้เปิด auto-update ในแท็บ **Marketplaces** ของ `/plugin`

ใช้ในทีม ให้ **ปักรุ่น** เพื่อไม่ให้กฎเปลี่ยนกลาง sprint (ดู [CHANGELOG.md](CHANGELOG.md)):

```sh
# npx skills ปักที่ tag และเขียน skills-lock.json พร้อม hash
npx skills add "https://github.com/fonewspyy/senior-engineer-skills.git#v2.1.1" --skill '*'

# GitHub CLI v2.90.0+ (รัน `gh auth login` ก่อน ยิง API หนึ่งครั้งต่อหนึ่ง skill)
gh skill install fonewspyy/senior-engineer-skills --all --pin v2.1.1

# หรือ clone แล้วคัดลอก
git clone --branch v2.1.1 --depth 1 https://github.com/fonewspyy/senior-engineer-skills.git
cp -r senior-engineer-skills/skills/* ~/.claude/skills/     # ใช้ได้ทุกโปรเจกต์
cp -r senior-engineer-skills/skills/* .claude/skills/       # เฉพาะโปรเจกต์นี้
```

## ร่วมพัฒนา

ยินดีรับ issue และ PR โดยเฉพาะข้อใหม่ในแคตตาล็อกที่มาจากเหตุการณ์จริง อ่าน [CONTRIBUTING.md](CONTRIBUTING.md) ก่อน
(ภาษาอังกฤษ) ถ้าชุดนี้ช่วยคุณได้ กด ⭐ ให้คนอื่นเจอง่ายขึ้น

## License

[MIT](LICENSE) · `skills/humanizer/` เป็นของ Siqi Chen · `skills/grill-with-docs/`, `skills/grilling/`, `skills/domain-modeling/` เป็นของ Matt Pocock ทั้งหมดเป็น MIT
