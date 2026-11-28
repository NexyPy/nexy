# सर्वर मोड और क्लाइंट मोड

एक नेक्सी प्रोजेक्ट या तो **सर्वर-रेंडर्ड** या **क्लाइंट-रूटेड** है, जैसे कि Next.js प्रोजेक्ट या तो सर्वर या क्लाइंट ऐप पर रेंडर किए गए पेज हैं। `useCSR` में `nexyconfig.py` चुनता है। सर्वर मोड क्लाइंट नेविगेशन में अलग-अलग मार्गों को भी चुन सकता है।

## सर्वर मोड (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- पृष्ठ `.nexy`, `.md` या `.mdx` फ़ाइलें `src/routes/` के अंतर्गत हैं।
- मूल `layout.nexy` का स्वामी `<!DOCTYPE html>`, `<html>`, `<head>` और `<body>` है।
- क्लाइंट घटकों (React, Vue, Svelte, Solid या Preact) को **द्वीपों** के रूप में अनुमति दी जाती है: आप `.nexy` पृष्ठ से एक आयात करते हैं और यह ब्राउज़र में हाइड्रेट होता है। देखें [द्वीप](../../rendering/islands.md)।
- एक क्लाइंट घटक कभी भी एक रूट नहीं होता जब तक कि उसमें `@nexy csr` मार्कर न हो। `src/components/` में अचिह्नित घटकों को रखें।
- एक समय में एक ग्राहक ढांचा।

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## क्लाइंट मोड (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- पेज आपके क्लाइंट फ्रेमवर्क की फ़ाइलें हैं: `.tsx` के लिए React, `.vue`, `.svelte`।
- `.md` और `.mdx` फ़ाइलें वैध रूट रहती हैं: नेक्सी उन्हें क्लाइंट लेआउट के अंदर सर्वर पर प्रस्तुत करता है, और क्लाइंट राउटर वहां से नेविगेशन लेता है।
- किसी भी फ्रेमवर्क का रूट लेआउट (`layout.tsx`, `layout.vue`, `layout.svelte`) का मालिक है `<!DOCTYPE html>`, `<html>`, `<head>` और `<body>`, जैसे Next.js ऐप राउटर का रूट लेआउट। नेक्सी इसे पहली प्रतिक्रिया के लिए नोड में प्रस्तुत करता है और फ्रेमवर्क पूरे दस्तावेज़ को हाइड्रेट करता है। [layout.tsx](../../views/react/differences.md) देखें।
- `.py` फ़ाइलें एपीआई हैंडलर हैं जो क्लाइंट मार्गों के बगल में FastAPI द्वारा प्रदान की जाती हैं।
- कोई `.nexy` फ़ाइल नहीं है, और कोई `layout.nexy` भी नहीं है।
- पेजों के बीच नेविगेशन ब्राउज़र में होता है।

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## एक सर्वर प्रोजेक्ट में एक सीएसआर मार्ग

हां, एक सर्वर-मोड प्रोजेक्ट एक रूट समूह को क्लाइंट राउटर को सौंप सकता है जबकि हर दूसरा पेज सर्वर-रेंडर किया हुआ रहता है। `useCSR = False` रखें और मार्ग को चिह्नित करें।

`.nexy` पेज में, `csr = True` को फ्रंटमैटर में रखें:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

फ़्रेमवर्क रूट में, `// @nexy csr` को पहली पंक्ति के रूप में जोड़ें:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

रूट `layout.nexy` के पास अभी भी सर्वर पेजों के लिए दस्तावेज़ का स्वामित्व है। एक चिह्नित फ्रेमवर्क मार्ग अपने दस्तावेज़ स्वामी के रूप में अपनी निर्देशिका में एक फ्रेमवर्क लेआउट का उपयोग कर सकता है:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

नेक्सी रूट मोड को `meta.json` और रूट तालिका में प्रकाशित करता है। ब्राउज़र क्लाइंट राउटर को केवल चिह्नित मार्गों पर बूट करता है। नेक्सी प्रति सीएसआर रूट समूह में एक क्लाइंट प्रविष्टि लिखता है, इसलिए एक सर्वर पेज अपना स्वयं का HTML रखता है और एक सीएसआर पेज हाइड्रेट रहता है। लिंक, क्रियाएँ और `useBasePath` दोनों तरफ समान सार्वजनिक यूआरएल रखें।

असंभव-फ़ाइल जांच अभी भी लागू होती है: `src/routes/` के अंतर्गत एक अचिह्नित क्लाइंट फ़ाइल अस्वीकार कर दी जाती है, एक पूर्ण क्लाइंट प्रोजेक्ट प्रत्येक `.nexy` रूट को अस्वीकार कर देता है, और एक `.nexy` पृष्ठ एक चिह्नित सीएसआर रूट के साथ एक निर्देशिका साझा नहीं कर सकता है। अचिह्नित घटकों को `src/components/` पर ले जाएँ।

## क्या अस्वीकार किया गया है

नेक्सी `nx dev`, `nx start` और `nx build` से पहले प्रोजेक्ट की जांच करता है और फाइलों की सूची के साथ रुकता है:

| मोड | अस्वीकृत | संदेश |
|---|---|---|
| सर्वर | `src/routes/` के अंतर्गत `.tsx`, `.jsx`, `.vue` या `.svelte` को अचिह्नित किया गया | मार्ग को `@nexy csr` से चिह्नित करें, घटक को `src/components/` पर ले जाएं, या `useCSR = True` सेट करें |
| सर्वर | चिह्नित सीएसआर मार्ग के समान निर्देशिका में एक `.nexy` पृष्ठ | `.nexy` पृष्ठ को स्थानांतरित करें या मार्ग को `.nexy` पृष्ठ के रूप में लिखें |
| ग्राहक | `src/routes/` के अंतर्गत कोई भी `.nexy` फ़ाइल | उन्हें फ्रेमवर्क घटकों के रूप में लिखें, या सेट करें `useCSR = False` |
| दोनों | `useFF` में एक से अधिक फ्रंटएंड फ्रेमवर्क | `useFF must configure exactly one frontend framework` |
| ग्राहक | `useRouter` (मॉड्यूलर राउटर) | `useCSR requires file-based routing` |
| ग्राहक | नहीं `useFF` | `useCSR requires a client framework` |

`_` या `.` से शुरू होने वाली फ़ाइलों और फ़ोल्डरों को इस जाँच द्वारा अनदेखा कर दिया जाता है।

## कौन सा

- **सामग्री, विपणन, दस्तावेज़, एसईओ-प्रथम साइटें**: द्वीपों के साथ सर्वर मोड।
- **समृद्ध क्लाइंट नेविगेशन वाले डैशबोर्ड और ऐप्स**: क्लाइंट मोड।
- **एक ऐप-जैसे अनुभाग वाली एक सामग्री साइट**: एक चिह्नित सीएसआर मार्ग समूह के साथ सर्वर मोड।
- **शीर्ष पर एक क्लाइंट ऐप के साथ एक Python एपीआई**: क्लाइंट मोड, पृष्ठों के बगल में `.py` हैंडलर के साथ।

## अगले चरण

- [लेआउट](layouts/README.md)
- [प्रतिपादन](../../rendering/README.md)
- [कॉन्फ़िग](../../reference/config.md)
