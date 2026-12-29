<div dir="rtl">

# اعمل إعلان فيديو قصير لأي منتج

سكيل للمساعدين الأذكياء. بتقول للمساعد عاوز إعلان لإيه، وهو بيطلّع لك فيديو طولي جاهز (1080×1920) لريلز وتيك توك وشورتس: كلام بيتكتب مع الصوت، صور المنتج، موسيقى، مؤثرات، وزرار في الآخر.

[English](README.en.md) · **[إيه اللي تقدر تغيّره؟ المنتج والألوان والخط والصوت والموسيقى](short-video-ad/guide-ar.md)**

<p align="center"><a href="docs/vodafone-demo.mp4"><img src="docs/vodafone-demo.gif" width="300" alt="إعلان فودافون التجريبي"></a></p>

**[⬇ نزّل الفيديو بالصوت والموسيقى](https://github.com/amanyelbadryy/short-video-ad/raw/main/docs/vodafone-demo.mp4)**: إعلان تجريبي غير رسمي لفودافون. المشروع مالوش علاقة بالشركة، والرسومات من عندنا ومن غير اللوجو الرسمي.

### صور من الإعلان

مشاهد الإعلان بالترتيب. دوس على أي صورة تكبر.

<p dir="rtl" align="center">
<a href="docs/scenes/1.jpg"><img src="docs/scenes/1.jpg" width="23%" alt="بس اللي بنحبهم صوتهم دايمًا جنبنا"></a>
<a href="docs/scenes/2.jpg"><img src="docs/scenes/2.jpg" width="23%" alt="مع فودافون رنّة واحدة وتبقى وسط حبايبك"></a>
<a href="docs/scenes/3.jpg"><img src="docs/scenes/3.jpg" width="23%" alt="اتكلّم براحتك"></a>
<a href="docs/scenes/4.jpg"><img src="docs/scenes/4.jpg" width="23%" alt="النت معاك"></a>
<a href="docs/scenes/5.jpg"><img src="docs/scenes/5.jpg" width="23%" alt="فودافون كاش"></a>
<a href="docs/scenes/6.jpg"><img src="docs/scenes/6.jpg" width="23%" alt="ادفع فواتيرك"></a>
<a href="docs/scenes/7.jpg"><img src="docs/scenes/7.jpg" width="23%" alt="في أبلكيشن أنا فودافون"></a>
<a href="docs/scenes/8.jpg"><img src="docs/scenes/8.jpg" width="23%" alt="فودافون دايمًا جنبك، نزّله دلوقتي"></a>
</p>

## بيشتغل على إيه؟

أي مساعد يقدر يفتح ملفات ويشغّل أوامر.

| البرنامج | مكان فولدر `short-video-ad` |
|---|---|
| **Claude** (الموقع والتطبيق) | ارفع ملف [`short-video-ad.skill`](short-video-ad.skill) من صفحة السكيلز في الإعدادات |
| **Claude Code** | `~/.claude/skills/` |
| **ChatGPT Codex** | `~/.agents/skills/`، أو `.agents/skills/` جوه مشروعك |
| **Gemini CLI** | `~/.gemini/skills/`، أو `.gemini/skills/` جوه مشروعك |
| **Google Antigravity** | `.agents/skills/` جوه مشروعك، أو `~/.gemini/config/skills/` لكل المشاريع |

**أسهل طريقة لأي برنامج فيهم:** نزّل المشروع ده (زرار Code الأخضر، وبعدين Download ZIP)، فكّه، افتح الفولدر في البرنامج، واكتب: «اعمل إعلان لمنتجي». المساعد هيلاقي التعليمات لوحده.

**شات ChatGPT أو Gemini العادي على الموقع:** ممكن يساعدك في الكلام والإعدادات، بس غالبًا مش هيقدر يطلّع الفيديو، لأنه محتاج يشغّل متصفح وبرنامج فيديو. استخدم Codex أو Gemini CLI أو Antigravity.

الأماكن دي بتتغير مع التحديثات. لو البرنامج مش شايف السكيل، قوله: «اقرأ الملف short-video-ad/SKILL.md واشتغل بيه».

## محتاج يكون متسطّب

Python و Node.js و ffmpeg. قول للمساعد «سطّب اللي ناقص»، أو بنفسك:

</div>

```bash
pip install -r requirements.txt
```

```bash
npm install playwright && npx playwright install chromium
```

<div dir="rtl">

## جرّب المثال

</div>

```bash
python short-video-ad/scripts/build.py examples/vodafone-demo/ad.json video
```

<div dir="rtl">

الفيديو هيطلع في `examples/vodafone-demo/build`. دي نفس مشاهد الإعلان وكلامه وألوانه، بس بالخط المرفق ومؤثرات فقط: التعليق الصوتي والموسيقى وخط العناوين اللي في الفيديو مش مرفقين. ضيف صوتك وموسيقتك، أو غيّر المنتج والألوان من [التعليمات](short-video-ad/guide-ar.md).

## الصوت والموسيقى

المشروع مفيهوش أصوات ولا موسيقى جاهزة. هات تسجيلك، أو اعمل صوت من موقع زي ElevenLabs، والموسيقى من موقع زي Suno ([برومبتات جاهزة](short-video-ad/references/music.md)). المواقع دي ممكن تكون بفلوس، والاستخدام التجاري له شروط.

## الرخصة

الكود برخصة [MIT](LICENSE)، يعني أي حد يستخدمه ويعدّله. الخط المرفق IBM Plex Sans Arabic برخصة [OFL](short-video-ad/assets/fonts/OFL.txt). فيديو المثال للعرض بس: الصوت والموسيقى اللي فيه مش ضمن الرخصة، واسم فودافون ملك أصحابه.

</div>
