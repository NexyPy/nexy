# मैं डॉकहोल्ड पर नेक्सी ऐप कैसे तैनात करूं?

दो बदलावों के साथ [डिप्लॉय](README.md#docker) से डॉकरफाइल का उपयोग करें, `useWorkers` सेट करें, प्रोजेक्ट को GitHub पर पुश करें, और रिपॉजिटरी से ऐप बनाएं। डॉकहोल्ड छवि बनाता है और उसे HTTPS URL पर प्रस्तुत करता है।

## डॉकरफ़ाइल तैयार करें

डॉकहोल्ड रिपॉजिटरी के रूट पर `Dockerfile` बनाता है और कंटेनर को रूट के रूप में शुरू नहीं करता है। जब `nx start` चलता है, तो नेक्सी `__nexy__/` को लिखता है और होम डायरेक्टरी में एक `.nexy` फ़ोल्डर बनाता है, इसलिए दोनों को किसी अन्य उपयोगकर्ता द्वारा लिखने योग्य होना चाहिए। [तैनाती](README.md#docker) से डॉकरफ़ाइल में दो बदलाव करें:

```dockerfile filename="Dockerfile"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

उनके बिना सर्वर स्टार्टअप पर `PermissionError: [Errno 13] Permission denied: '/.nexy'` के साथ रुक जाता है।

डॉकहोल्ड `PORT` सेट करता है, और डॉकरफाइल का स्टार्ट कमांड इसे पढ़ता है।

## श्रमिकों की संख्या निर्धारित करें

`nx start` डिफ़ॉल्ट रूप से मशीन के प्रति सीपीयू में एक प्रक्रिया चलती है। एक कंटेनर में, वह होस्ट की सीपीयू गिनती है, न कि ऐप को दिया गया शेयर, और प्रत्येक प्रक्रिया पूरे एप्लिकेशन को लोड करती है। `nexyconfig.py` में संख्या सेट करें:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

जब आप ऐप को अधिक मेमोरी दें तो इसे बढ़ाएं।

## ऐप बनाएं

`Dockerfile`, `uv.lock` और `package-lock.json` के साथ प्रोजेक्ट को आगे बढ़ाएं। फिर रिपॉजिटरी भरकर डिप्लॉयमेंट फॉर्म खोलें, फ़ील्ड्स की समीक्षा करें और ऐप बनाएं:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

रनटाइम पर लिखी गई फ़ाइलें तैनाती से नहीं बचती हैं। उन्हें रखने के लिए [ऐप स्टोरेज](https://dockhold.eu/docs/concepts/app-storage) देखें।

## परिनियोजन की जाँच करें

पुश करने से पहले, छवि बनाएं और इसे रूट के अलावा किसी अन्य उपयोगकर्ता के रूप में चलाएं:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

`http://localhost:8000/` खोलें। पेज का उत्तर 200 होना चाहिए और इसमें स्टाइलशीट और स्क्रिप्ट टैग शामिल होने चाहिए। फिर इसकी तुलना डॉकहोल्ड यूआरएल के पेज से करें।
