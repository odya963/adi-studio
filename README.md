# Adi Studio — وكيل ذكاء اصطناعي وصناعة فيديو

تطبيق ويب عربي كامل: وكيل ذكاء اصطناعي يدمج **Claude (Anthropic)** وأي
نموذج متوافق مع OpenAI، مع **توليد فيديو** محلي فعلي وموضع جاهز لربط
**Muse Video من ميتا**. بلا أي مكتبات خارجية: بايثون 3.10+ وffmpeg فقط.

> هذا المشروع كود فقط. لا يحتوي أي محادثات أو بيانات شخصية، والمفاتيح
> والذاكرة والفيديوهات المولّدة مستثناة في `.gitignore`.

## التنزيل

[⬇️ نزّل التطبيق (ZIP)](https://github.com/odya963/adi-studio/archive/refs/heads/main.zip)

فكّ الضغط ثم شغّل `python3 server.py` وافتح `http://localhost:8000`.

## شكل التطبيق

| الرئيسية والمحادثة | توليد الفيديو | المهارات |
|---|---|---|
| ![الرئيسية](docs/screenshots/home.svg) | ![الفيديو](docs/screenshots/video.svg) | ![المهارات](docs/screenshots/skills.svg) |

## الميزات

- **محادثة مع الوكيل**: اختيار المزود (Claude أولًا إن وُجد مفتاحه، ثم
  أي نموذج متوافق، ثم وضع محلي يعمل دون مفاتيح).
- **دمج Claude**: عبر Anthropic Messages API بمفتاح `ANTHROPIC_API_KEY`
  ونموذج قابل للضبط `CLAUDE_MODEL`.
- **خطة فيديو من فكرة**: عنوان وخطّاف ومشاهد ووصف ووسوم بصيغة JSON.
- **توليد فيديو محلي**: يحوّل المشاهد إلى MP4 عمودي 720×1280 بمشاهد
  متحركة وكتابة كبيرة، قابل للتنزيل، دون أي تكلفة.
- **Muse Video (ميتا)**: موضع ربط جاهز؛ ضع `MUSE_VIDEO_API_URL` و
  `MUSE_VIDEO_API_KEY` إن توفر لك وصول، وإلا يصرّح التطبيق بأنه غير مربوط
  بدل ادعاء التوليد.
- **حلقة تعلّم مهارات**: علّم الوكيل مهارة من الواجهة فتُحفظ Markdown
  وتدخل في إجاباته اللاحقة.
- **ذاكرة ملاحظات** محلية في `data/memory.json` (لا تُنشر).
- **لوحة حالة** تبين المزودين الجاهزين وحالة Muse Video وعدد المهارات.

## التشغيل

```bash
export ANTHROPIC_API_KEY="مفتاحك"        # اختياري
export CLAUDE_MODEL="claude-sonnet-4-5"  # اختياري
python3 server.py                        # http://localhost:8000
```

## قابلية التطوير

- مزود نموذج جديد: صنف في `app/providers/` فيه `name` و`available` و
  `chat()`، وسجّله في `PROVIDERS` داخل `app/agent.py`.
- أداة جديدة: دالة في `app/` ومسار في `server.py`.
- مزود فيديو جديد: على نمط `app/video.py`.
- مهارة جديدة: ملف Markdown في `skills/`.

## الاختبارات

```bash
python3 -m unittest discover -s tests
```

رخصة MIT.
