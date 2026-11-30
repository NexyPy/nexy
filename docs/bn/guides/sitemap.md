# আমি কিভাবে একটি Nexy সাইটে sitemap.xml এবং robots.txt যোগ করব?

`nexyconfig.py`-এ `useSiteUrl` সেট করুন: Nexy তারপর `/sitemap.xml` পরিবেশন করে, যা প্রকল্পের প্রতিটি স্ট্যাটিক পৃষ্ঠা তালিকাভুক্ত করে এবং একটি `/robots.txt` যা সার্চ ইঞ্জিনকে নির্দেশ করে।

## এটি `useSiteUrl` দিয়ে চালু করুন

`useSiteUrl` সাইটটির সর্বজনীন উত্স, একটি সার্চ ইঞ্জিন দেখতে পায়:

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel


class NexyConfig(NexyConfigModel):
    useSiteUrl = "https://example.com"
```

`nx dev` এবং `nx start` তারপর উভয় ফাইলের উত্তর দিন। `useSiteUrl` ছাড়া কোনটিই বিদ্যমান নেই, তাই একটি প্রকল্প কখনই তার ডেভ সার্ভারের URL ভুল করে প্রকাশ করে না।

## সাইটম্যাপ তালিকা কি

সাইটম্যাপ প্রতিটি পৃষ্ঠাকে `useSiteUrl`-এ একটি সম্পূর্ণ URL হিসেবে দেয়:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://example.com/</loc></url><url><loc>https://example.com/about</loc></url></urlset>
```

একটি রুট তালিকাভুক্ত করা হয় যখন এটি একটি স্থির পথে একটি `GET` এর HTML এর উত্তর দেয়:

<!-- router:fbr,custom -->
- একটি পৃষ্ঠা (`.nexy`, `.md`, `.mdx`, `.tsx`, `.jsx`, `.vue`, `.svelte`) তালিকাভুক্ত করা হয়েছে;
- একটি গতিশীল পৃষ্ঠা, যেমন `src/routes/blog/[slug].nexy`, তালিকাভুক্ত করা হয় যখন এটি সংজ্ঞায়িত করে `static_params()` (নীচে দেখুন), এবং অন্যথায় বাদ দেওয়া হয়: Nexy এর মানগুলি জানতে পারে না;
- একটি Python রুট হ্যান্ডলার JSON উত্তর দেয়, তাই এটি বাদ দেওয়া হয়।
<!-- /router -->

<!-- router:modular -->
- একটি কন্ট্রোলার রুট যা HTML এর উত্তর দেয়, `@UseResponse(response_class=HTMLResponse)`, তালিকাভুক্ত করা হয়;
- পাথ প্যারামিটার সহ একটি রুট, যেমন `/users/{id}`, বাদ দেওয়া হয়: Nexy এর মান জানতে পারে না, তাই [আপনার নিজের সাইটম্যাপ লিখুন](#write-your-own-instead);
- JSON এর উত্তর দেয় এমন একটি রুট বাদ দেওয়া হয়েছে।
<!-- /router -->

API স্কিমা (`include_in_schema=False`) থেকে লুকানো একটি রুটও বাদ দেওয়া হয়েছে।

## static_params সহ একটি গতিশীল রুটের পৃষ্ঠাগুলি তালিকাভুক্ত করুন

একটি গতিশীল পৃষ্ঠার কোনো নির্দিষ্ট পথ নেই, তাই সাইটম্যাপের মান প্রয়োজন। পৃষ্ঠার ফ্রন্টম্যাটারে `static_params()` সংজ্ঞায়িত করুন এবং প্রতি প্যারামিটারে একটি কী সহ প্রতি পৃষ্ঠায় একটি ডিক্ট ফেরত দিন:

<!-- router:fbr,custom -->
```nexy filename="src/routes/blog/[slug].nexy"
---
slug: prop[str]


def static_params():
    return [{"slug": "hello"}, {"slug": "second-post"}]
---
<h1>{{ slug }}</h1>
```

সাইটম্যাপ প্রতি লিপিতে একটি ইউআরএল তালিকাভুক্ত করে:

```xml
<url><loc>https://example.com/blog/hello</loc></url><url><loc>https://example.com/blog/second-post</loc></url>
```

- `static_params()` হতে পারে `async`, একটি ডাটাবেস বা একটি API থেকে মান পড়তে।
- প্রতিটি মান URL-এনকোডেড। একটি ক্যাচ-অল পৃষ্ঠা, যেমন `[...path].nexy`, তার মান `/` রাখে।
- যদি ফাংশন উত্থাপিত হয়, বা ডিক্টে একটি প্যারামিটারের অভাব থাকে, তাহলে পৃষ্ঠাটি ছেড়ে দেওয়া হয়। Nexy টার্মিনালে একটি সতর্কতা প্রিন্ট করে এবং সাইটম্যাপ এখনও উত্তর দেয়।
- Nexy ফাংশনটিকে উৎপন্ন মডিউলের শীর্ষে নিয়ে যায়। এটি ফ্রন্টম্যাটারের আমদানি এবং মডিউল স্তরে সংজ্ঞায়িত নামগুলি দেখে, ফ্রন্টম্যাটারের অন্যান্য ভেরিয়েবলগুলি নয়।
<!-- /router -->

<!-- router:modular -->
`static_params()` `src/routes` এর পৃষ্ঠাগুলির অন্তর্গত। একটি পাথ প্যারামিটার সহ একটি নিয়ামক রুট কভার করা হয় না: [আপনার নিজস্ব সাইটম্যাপ লিখুন](#write-your-own-instead) এর URL গুলি তালিকাভুক্ত করতে।
<!-- /router -->

## এটি `robots.txt` পরিবেশন করে

```text
User-agent: *
Allow: /

Sitemap: https://example.com/sitemap.xml
```

## পরিবর্তে আপনার নিজের লিখুন

আপনার নিজের ফাইল সর্বদা জয়ী হয়, এবং Nexy কখনই এটিকে ওভাররাইট করে না:

- `public/robots.txt` বা `public/sitemap.xml` পরিবেশন করা হয় যেমনটি হয়, `public/` এর প্রতিটি ফাইল যেভাবে হয়;
- প্রকল্পের একটি রুট `/robots.txt` বা `/sitemap.xml` এর পথ ধরে রাখে।

পৃষ্ঠাগুলির জন্য আপনার নিজস্ব সাইটম্যাপ লিখুন `static_params()` তালিকাভুক্ত করা যাবে না, যেমন একটি পাথ প্যারামিটার সহ একটি নিয়ামক রুট।

## পরবর্তী পদক্ষেপ

- [পৃষ্ঠা মেটাডেটা](../routing/fbr/pages/metadata.md): শিরোনাম এবং বর্ণনা সার্চ ইঞ্জিন দেখায়
- [কনফিগারেশন](../reference/config.md): প্রতিটি সেটিং এর `nexyconfig.py`
- [স্থাপন ](../deployment/README.md): উৎপাদনে প্রকল্প পরিবেশন
