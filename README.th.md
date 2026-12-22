# senior-engineer-skills

![senior-engineer-skills: principal-engineer → search-first → nohell → proof → peer-review](assets/social-preview.png)

**ชุด Agent Skills ที่ทำให้ coding agent คิดแบบวิศวกรอาวุโสก่อนลงมือ และหลบให้ทันทีเมื่อคุณสั่ง**

> ฉบับนี้แปลจาก [README.md](README.md) ซึ่งเป็นต้นฉบับ · เนื้อหา skill ทุกตัวเป็นภาษาอังกฤษตั้งแต่ v2.0.0
> Claude อ่านแล้วตอบเป็นภาษาไทยได้ตามปกติ

ปัญหาของ agent ไม่ใช่เขียนโค้ดไม่เป็น แต่คือ **ลงมือเร็วเกินไป** ก่อนรู้ว่างานนี้กระทบอะไร ก่อนกฎธุรกิจชัด
ก่อนมีใครถามว่า `n` จะโตแค่ไหน แล้วสร้างหนี้เร็วกว่าคนหลายเท่า ชุดนี้จึงไม่ใช่กองกฎเพิ่ม แต่เป็น**ลำดับการคิด**ที่ agent ทำเป็นค่าเริ่มต้น:

```
งานเข้ามา
   ↓
principal-engineer   เลือกเลน: เล็กมาก / ทางด่วน / เต็ม — งานเล็กอยู่เล็ก
   ↓
impact map + ask gate  งานนี้แตะอะไร และยังไม่รู้อะไร
   ↓
router               งานแบบนี้ต้องมองผ่านเลนส์ไหน (performance, ข้อมูล, ความปลอดภัย, UI…)
   ↓
nohell               เขียนแบบนี้แล้วจะกลายเป็นนรกไหม
   ↓
proof                รันของจริง อ่าน diff ตัวเอง ลบของที่ถูกแทน
```

**คุณเป็นคนตัดสิน** ทุกขั้นเป็นค่าเริ่มต้น สั่งว่า "ข้าม impact map", "ทำเลย" หรือ "รู้ความเสี่ยงแล้ว" agent ทำตามทันที
ถ้าทางลัดนั้นเสี่ยงต่อข้อมูล เงิน หรือความปลอดภัย จะเตือนแค่ประโยคเดียวครั้งเดียวแล้วทำต่อ
รายละเอียดอยู่ที่ [`principal-engineer` § Overrides](skills/principal-engineer/SKILL.md)

**ทำคนเดียวหรือทำเป็นทีม ปรับตามให้** มาตรฐานคุณภาพเท่ากัน ต่างกันที่การประสานงาน ทำคนเดียว: ตัวคุณในอนาคตคือเพื่อนร่วมทีม
จดการตัดสินใจเฉพาะเรื่องที่ย้อนกลับยาก งานเสี่ยงได้การรีวิวรอบสองจาก agent ที่ไม่เห็นบริบทเดิม และไม่มีพิธี PR ถ้าไม่ต้องการ
ทำเป็นทีม: ซอยงานให้รีวิวได้ เช็ก PR ที่เปิดอยู่ก่อนเริ่ม เคารพ `CODEOWNERS` และเขียน handoff ให้คนที่ไม่รู้บริบทอ่านเข้าใจ
ระบบอ่านโหมดจาก repo หรือจากที่คุณบอก — [`principal-engineer` § Solo or team](skills/principal-engineer/SKILL.md)

## เริ่มใช้

```sh
npx skills add fonewspyy/senior-engineer-skills
```

แล้วชี้ `AGENTS.md` / `CLAUDE.md` ของโปรเจกต์ไปที่ `skills/principal-engineer/SKILL.md` เป็นด่านแรก

ใช้ในทีม ให้ **ปักรุ่น** เพื่อไม่ให้กฎเปลี่ยนกลาง sprint (ดู [CHANGELOG.md](CHANGELOG.md)):

```sh
# npx skills — ปักที่ tag และเขียน skills-lock.json พร้อม hash
npx skills add "https://github.com/fonewspyy/senior-engineer-skills.git#v2.1.1" --skill '*'

# GitHub CLI v2.90.0+ (รัน `gh auth login` ก่อน — ยิง API หนึ่งครั้งต่อหนึ่ง skill)
gh skill install fonewspyy/senior-engineer-skills --all --pin v2.1.1

# หรือ clone แล้วคัดลอก
git clone --branch v2.1.1 --depth 1 https://github.com/fonewspyy/senior-engineer-skills.git
cp -r senior-engineer-skills/skills/* ~/.claude/skills/     # ใช้ได้ทุกโปรเจกต์
cp -r senior-engineer-skills/skills/* .claude/skills/       # เฉพาะโปรเจกต์นี้
```

## มีอะไรบ้าง

ตารางเต็มพร้อมคำถามที่แต่ละ skill ตอบอยู่ใน [README.md](README.md#whats-inside) ที่เด่นในรุ่นนี้:

- **principal-engineer** — จุดเข้าของทุกงาน: เลือกเลน, Impact Map, Ask Gate, router และนโยบาย Overrides
- **search-first** (ใหม่ 2.1) — ค้นก่อนเขียน: ใน repo ประวัติ ของที่ติดตั้งอยู่ เอกสารทางการของเวอร์ชันที่ใช้จริง open source และสกิลที่มีอยู่แล้ว
- **peer-review** (ใหม่ 2.1) — รีวิวงานคนอื่น เตรียม PR ให้รีวิวง่าย ตอบคอมเมนต์ และการรีวิวรอบสองสำหรับคนทำคนเดียว
- **grill-with-docs** (ใหม่ 2.1) — สัมภาษณ์ทีละรอบจนแผนชัด แล้วเขียน glossary และ ADR ไปพร้อมกัน (ใช้ `grilling` + `domain-modeling`
  จาก [mattpocock/skills](https://github.com/mattpocock/skills), MIT — มาในชุดครบ ไม่ต้องติดตั้งแยก)
- **performance** — วาง Big-O ตั้งแต่ออกแบบ: `n` เท่าไหร่ตอนนี้และอีกสองปี งบความซับซ้อนของแต่ละงานที่ผู้ใช้รอ
  และโครงสร้างข้อมูลที่ทำให้ได้ตามงบ (O(1) ด้วย hash/ดัชนี, pagination, batch แทน N+1) วัดก่อนค่อย optimise
- **architecture** — ของอยู่ตรงไหน ใครเรียกใครได้ และ**โครงเดียวกันทั้งโปรเจกต์**: โมดูลชนิดเดียวกันมี layout ชื่อ และชั้นเหมือนกัน
  สร้างจาก scaffold เดียว และมีตัวตรวจที่ fail เมื่อโมดูลใหม่ไม่เข้ารูป
- **nohell** — แคตตาล็อก anti-pattern แบบ 498-entry catalog: 498 entries across 31 categories
- **humanizer** — ทำให้ข้อความไม่ดูเหมือน AI เขียน คัดลอกมาจาก [blader/humanizer](https://github.com/blader/humanizer) (MIT)

## แคตตาล็อก

ระดับความรุนแรง: **P1** 164 ข้อมูลผิด หาย ซ้ำ โดยไม่มีใครรู้ · รั่ว · เงินเคลื่อนผิด ·
**P2** 174 พังแบบดังแต่กู้ได้โดยไม่แตะข้อมูลย้อนหลัง · **P3** 160 ต้นทุนการอ่านและดูแล

ทุกข้อบอกว่าใช้กับ stack ไหน 369 entries (74%) ใช้ได้ทุกที่ ร้าน Python + PostgreSQL ที่ไม่มีแอปมือถือ
reads 420 of 498 entries and skips the other 78 (อ่าน 420 ข้อ ข้ามที่เหลือได้)

`hell-rules.yaml` มี 68 machine-checkable rules ตัวตรวจ `scripts/nohell-check.py` รันเฉพาะกฎแบบ regex กับบรรทัดที่**เพิ่ม**ใน `git diff`
กฎที่เหลือต้องใช้ฐานข้อมูล เครื่องมือภายนอก หรือคนอ่าน และรายงานจะนับให้เห็นทุกครั้งว่าไม่ได้รัน
ใช้คัดว่าไฟล์ไหนควรอ่านก่อน ไม่ใช่ใช้ block — บั๊กจริงส่วนใหญ่เป็นเชิงความหมาย ซึ่ง skill เป็นตัวจับ

## ร่วมพัฒนา

ยินดีรับ issue และ PR โดยเฉพาะข้อใหม่ในแคตตาล็อกที่มาจากเหตุการณ์จริง อ่าน [CONTRIBUTING.md](CONTRIBUTING.md) ก่อน
(ภาษาอังกฤษ) ถ้าชุดนี้ช่วยคุณได้ กด ⭐ ให้คนอื่นเจอง่ายขึ้น

## License

[MIT](LICENSE) · `skills/humanizer/` เป็นของ Siqi Chen · `skills/grill-with-docs/`, `skills/grilling/`, `skills/domain-modeling/` เป็นของ Matt Pocock — ทั้งหมด MIT
