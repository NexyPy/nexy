# .nexy फ़ाइलें

एक `.nexy` फ़ाइल एक घटक है: Python शीर्ष पर, HTML बीच में, सीएसएस नीचे।

**शुरू करने से पहले:** [त्वरित शुरुआत](../../getting-started/quick-start.md) द्वारा बनाया गया एक प्रोजेक्ट। एक `.nexy` फ़ाइल को किसी बिल्ड कॉन्फ़िगरेशन की आवश्यकता नहीं है: `nx dev` इसे सहेजने पर संकलित करता है।

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
from nexy import usePathname

slug: prop[str] = "untitled"
pathname = usePathname()
---
<article class="post">
  <h1>{{ slug }}</h1>
  <p>You are on {{ pathname }}</p>
</article>

<style>
  .post { max-width: 60ch; }
</style>
```
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/blog/post_view.nexy"
---
from nexy import usePathname

slug: prop[str] = "untitled"
pathname = usePathname()
---
<article class="post">
  <h1>{{ slug }}</h1>
  <p>You are on {{ pathname }}</p>
</article>

<style>
  .post { max-width: 60ch; }
</style>
```

नियंत्रक अपने पथ से `slug` गुजरता है:

```python filename="src/apps/blog/post_controller.py"
from nexy.decorators import Controller
from nexy.hooks import useViews


@Controller("/blog/{slug}")
class PostController:
    async def get(self, slug: str):
        return useViews("src/apps/blog/post_view.nexy", context={"slug": slug})
```
<!-- /router -->

## फ्रंटमैटर

दो `---` रेखाओं के बीच सब कुछ Python है। घटक संकलित होने पर आयात का समाधान हो जाता है; बाकी हर अनुरोध के लिए चलता है, इसलिए यह अनुरोध स्थिति को पढ़ सकता है।

| क्या | उदाहरण |
|---|---|
| एक मॉड्यूल आयात करें | `import json`, `from datetime import datetime` |
| एक घटक आयात करें | `from "@/components/card.nexy" import Card` |
| संपत्ति घोषित करें | `title: prop[str] = "Default"` |
| एक मान की गणना करें | `year = datetime.now().year` |
| अनुरोध पढ़ें | `pathname = usePathname()` |
| पेज कैश करें (ISR) | `revalidate = 60` |

## गुण

गुण घटक की एपीआई हैं। `prop[type]` प्रकार घोषित करता है, `= value` एक डिफ़ॉल्ट देता है। बिना किसी डिफ़ॉल्ट के संपत्ति को माता-पिता द्वारा पारित किया जाना चाहिए।

जो आयात उपनाम से शुरू होते हैं उनका समाधान `useAliases` के माध्यम से किया जाता है। सेटअप `nx new` मानचित्र `@` से `src` लिखता है, जिससे `@/components/card.nexy` का अर्थ `src/components/card.nexy` हो जाता है।

## टेम्पलेट

फ्रंटमैटर के नीचे Jinja2 के साथ HTML है। फ्रंटमैटर और गुणों से चर दायरे में हैं।

```html
{% for item in items %}
  <li>{{ item.name }}</li>
{% endfor %}

{% if user %}
  <p>Welcome, {{ user.name }}</p>
{% endif %}
```

ऑटोएस्केपिंग **पर** है: `{{ value }}` HTML-एस्केप्ड है, इसलिए विज़िटर द्वारा निर्धारित मान मार्कअप नहीं लिख सकता है। घटक, `children`, `<Slot />` और `useMetadata().html()` पहले से ही मार्कअप हैं और बच नहीं गए हैं। `{{ value | safe }}` केवल उस HTML के लिए लिखें जिसे आपने स्वयं लिखा या प्रस्तुत किया है, जैसे कि Markdown पृष्ठ। पुराने व्यवहार पर वापस जाने के लिए `useAutoescape = False` को `nexyconfig.py` में सेट करें।

> [!NOTE]
> JavaScript को लपेटें जिसमें `{% raw %}...{% endraw %}` में `{{` या `{%` हो। Vue और Svelte जैसे फ्रेमवर्क समान ब्रेसिज़ का उपयोग करते हैं।

## अवयव

कोई भी आयातित कॉल करने योग्य जिसका नाम बड़े अक्षर से शुरू होता है, उसे टैग के रूप में उपयोग किया जा सकता है। कंपाइलर इसे Jinja कॉल पर फिर से लिखता है: विशेषताएँ कीवर्ड तर्क बन जाती हैं।

<!-- router:fbr,custom -->
```nexy filename="src/routes/index.nexy"
---
from "@/components/card.nexy" import Card
from nexy import Audio
---
<Card title="Hello">
  <p>Child content</p>
</Card>

<Audio src="/theme.mp3" controls=True />
```
<!-- /router -->

<!-- router:modular -->
```nexy filename="src/apps/home_view.nexy"
---
from "@/components/card.nexy" import Card
from nexy import Audio
---
<Card title="Hello">
  <p>Child content</p>
</Card>

<Audio src="/theme.mp3" controls=True />
```
<!-- /router -->

अंतिम पंक्ति बिलकुल `{{ Audio("/theme.mp3", controls=True) }}` है। दोनों वाक्यविन्यास अंतर्निहित `Image`, `Link`, `Audio` और `Video` सहायकों के लिए मान्य हैं - [घटक](components.md#two-syntaxes-one-function) देखें।

बच्चों को चाइल्ड घटक के अंदर `<Slot />` (बड़े एस) के माध्यम से, और एक लेआउट के अंदर `{{ children }}` के माध्यम से प्रस्तुत किया जाता है।

विशेषता के अंदर Jinja के साथ एक परिकलित मान पास करें: `<Icon path="{{ icon }}" size="{{ size }}" />`। `path=icon` जैसा एक खाली नाम टेक्स्ट `icon` है, वेरिएबल नहीं। किसी घटक को सीएसएस वर्ग देने के लिए, एक `class_name` prop घोषित करें: `class` एक Python कीवर्ड है।

> [!NOTE]
> एक सहायक टैग हमेशा स्वतः बंद हो जाता है। `Link` को सामग्री पास करना उसके `children` तर्क (`<Link href="/about" children="About" />`) के माध्यम से होता है, तत्व सामग्री के माध्यम से नहीं।

## शैलियाँ

`<style>` ब्लॉक उस पृष्ठ से उत्सर्जित होते हैं जो उन्हें घोषित करता है। उनका दायरा नहीं है: दो घटकों में प्रयुक्त एक वर्ग का नाम एक वर्ग है। अपनी कक्षाओं को उपसर्ग या नामस्थान दें।

## नियम जो समय बचाते हैं

- प्रति फ़ाइल एक घटक. पास्कलकेस (`CopyChip.nexy`) में फ़ाइल नाम घटक नाम है। एक `.nexy` घटक को Python मॉड्यूल के रूप में आयात किया जाता है: नाम में एक हाइफ़न (`copy-chip.nexy`) संकलित नहीं होता है।
- उनका उपयोग करने से पहले props घोषित करें: एक अघोषित चर एक खाली स्ट्रिंग के रूप में प्रस्तुत होता है, क्योंकि Jinja2 का अपरिभाषित यहां चुप है।
- फ़ंक्शंस के अंदर साइड इफेक्ट्स रखें - प्रत्येक अनुरोध पर फ्रंटमैटर फिर से चलता है।

## अगले चरण

- [Markdown और MDX](markdown.md): सामग्री पृष्ठ
- [आईएसआर](../../rendering/isr.md): प्रति पथ एक पेज कैश करें
- [सीएसआर](../../rendering/csr.md): क्लाइंट-साइड रेंडरिंग
