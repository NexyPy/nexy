# আমি কীভাবে ডকহোল্ডে একটি নেক্সি অ্যাপ স্থাপন করব?

দুটি পরিবর্তনের সাথে [ডিপ্লয়](README.md#docker) থেকে Dockerfile ব্যবহার করুন, `useWorkers` সেট করুন, প্রকল্পটিকে GitHub-এ পুশ করুন এবং সংগ্রহস্থল থেকে অ্যাপ তৈরি করুন। ডকহোল্ড ছবিটি তৈরি করে এবং এটি একটি HTTPS URL এ পরিবেশন করে।

## ডকারফাইল প্রস্তুত করুন

ডকহোল্ড সংগ্রহস্থলের মূলে `Dockerfile` তৈরি করে এবং ধারকটিকে রুট হিসাবে শুরু করে না। যখন `nx start` চলে, তখন Nexy `__nexy__/`-এ লেখে এবং হোম ডিরেক্টরিতে একটি `.nexy` ফোল্ডার তৈরি করে, তাই উভয়ই অন্য ব্যবহারকারীর দ্বারা লেখার যোগ্য হতে হবে। [ডিপ্লয়](README.md#docker) থেকে ডকারফাইলে দুটি পরিবর্তন করুন:

```dockerfile filename="ডকারফাইল"
# build stage: give the group the owner's permissions on /app
RUN uv sync --frozen && uv run nx build && rm -rf node_modules && chmod -R g=u /app

# runtime stage, after ENV PATH: a home directory the server can write to
ENV HOME=/tmp
```

তাদের ছাড়া সার্ভারটি `PermissionError: [Errno 13] Permission denied: '/.nexy'` দিয়ে স্টার্টআপে থেমে যায়।

ডকহোল্ড সেট করে `PORT`, এবং ডকারফাইলের স্টার্ট কমান্ড এটি পড়ে।

## শ্রমিকের সংখ্যা নির্ধারণ করুন

`nx start` ডিফল্টরূপে মেশিনের প্রতি সিপিইউ একটি প্রক্রিয়া চালায়। একটি পাত্রে, এটি হোস্টের CPU গণনা, অ্যাপে দেওয়া শেয়ার নয় এবং প্রতিটি প্রক্রিয়া পুরো অ্যাপ্লিকেশন লোড করে। সংখ্যাটি `nexyconfig.py`-এ সেট করুন:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useWorkers = 1
```

আপনি অ্যাপটিকে আরও মেমরি দিলে এটি বাড়ান।

## অ্যাপটি তৈরি করুন

`Dockerfile`, `uv.lock` এবং `package-lock.json` দিয়ে প্রকল্পটি পুশ করুন। তারপরে পূরণকৃত সংগ্রহস্থলের সাথে স্থাপনার ফর্মটি খুলুন, ক্ষেত্রগুলি পর্যালোচনা করুন এবং অ্যাপ তৈরি করুন:

```text
https://app.dockhold.eu/new?repo=https://github.com/<owner>/<repo>&ref=oss-nexy
```

রানটাইমে লেখা ফাইলগুলি একটি স্থাপনা থেকে বাঁচে না। সেগুলি রাখতে [অ্যাপ স্টোরেজ](https://dockhold.eu/docs/concepts/app-storage) দেখুন।

## স্থাপনা চেক করুন

পুশ করার আগে, ছবিটি তৈরি করুন এবং এটিকে রুট ছাড়া অন্য ব্যবহারকারী হিসাবে চালান:

```bash
docker build -t my-app .
docker run --rm -p 8000:8000 --user 12345:0 my-app
```

খুলুন `http://localhost:8000/`। পৃষ্ঠাটি 200 উত্তর দিতে হবে এবং এর স্টাইলশীট এবং স্ক্রিপ্ট ট্যাগগুলি অন্তর্ভুক্ত করতে হবে। তারপর ডকহোল্ড ইউআরএলে পৃষ্ঠার সাথে এটি তুলনা করুন।
