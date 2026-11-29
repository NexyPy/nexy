# সার্ভার মোড এবং ক্লায়েন্ট মোড

একটি Nexy প্রজেক্ট হয় **সার্ভার-রেন্ডার করা** অথবা **ক্লায়েন্ট-রাউটেড**, যেমন একটি Next.js প্রোজেক্ট হয় সার্ভারে রেন্ডার করা পৃষ্ঠা বা ক্লায়েন্ট অ্যাপ। `useCSR` মধ্যে `nexyconfig.py` বেছে নেয়। সার্ভার মোড ক্লায়েন্ট নেভিগেশনের জন্য পৃথক রুটও বেছে নিতে পারে।

## সার্ভার মোড (`useCSR = False`)

```python filename="nexyconfig.py"
from nexy.core.models import NexyConfigModel
from nexy.frontend import react


class NexyConfig(NexyConfigModel):
    useFF = react()
```

- পৃষ্ঠাগুলি হল `.nexy`, `.md` বা `.mdx` ফাইল `src/routes/` এর অধীনে।
- মূল `layout.nexy` মালিক `<!DOCTYPE html>`, `<html>`, `<head>` এবং `<body>`।
- ক্লায়েন্ট উপাদানগুলি (React, Vue, Svelte, Solid বা Preact) **দ্বীপ** হিসাবে অনুমোদিত: আপনি একটি `.nexy` পৃষ্ঠা থেকে একটি আমদানি করেন এবং এটি ব্রাউজারে হাইড্রেট করে। [দ্বীপগুলি](../../rendering/islands.md) দেখুন।
- একটি ক্লায়েন্ট উপাদান কখনই একটি রুট নয় যদি না এটি `@nexy csr` মার্কার বহন করে। অচিহ্নিত উপাদানগুলি `src/components/` এ রাখুন।
- এক সময়ে একটি ক্লায়েন্ট ফ্রেমওয়ার্ক।

```text
src/
├─ routes/
│  ├─ layout.nexy         document
│  ├─ index.nexy          page
│  └─ api/users.py        API handler
└─ components/Counter.tsx island
```

## ক্লায়েন্ট মোড (`useCSR = True`)

```python filename="nexyconfig.py"
class NexyConfig(NexyConfigModel):
    useFF = react()
    useCSR = True
```

- পৃষ্ঠাগুলি হল আপনার ক্লায়েন্ট ফ্রেমওয়ার্কের ফাইল: `.tsx` React, `.vue`, `.svelte` এর জন্য।
- `.md` এবং `.mdx` ফাইলগুলি বৈধ রুটে থাকে: Nexy সেগুলিকে ক্লায়েন্ট লেআউটের ভিতরে সার্ভারে রেন্ডার করে এবং ক্লায়েন্ট রাউটার সেখান থেকে নেভিগেশন গ্রহণ করে।
- যেকোন ফ্রেমওয়ার্কের রুট লেআউট (`layout.tsx`, `layout.vue`, `layout.svelte`) এর রুট লেআউটের মতো `<!DOCTYPE html>`, `<html>`, `<head>` এবং `<body>` এর মালিক। Next.js অ্যাপ রাউটার। Nexy এটিকে প্রথম প্রতিক্রিয়ার জন্য নোডে রেন্ডার করে এবং ফ্রেমওয়ার্ক পুরো নথিটিকে হাইড্রেট করে। [layout.tsx](../../views/react/differences.md) দেখুন।
- `.py` ফাইলগুলি ক্লায়েন্ট রুটের পাশে FastAPI দ্বারা পরিবেশিত API হ্যান্ডলার।
- কোনো `.nexy` ফাইল নেই, এবং কোনো `layout.nexy` নেই।
- পৃষ্ঠাগুলির মধ্যে নেভিগেশন ব্রাউজারে ঘটে।

```text
src/routes/
├─ layout.tsx             document
├─ index.tsx              page
├─ users.tsx              page
└─ api/users.py           API handler
```

## একটি সার্ভার প্রকল্পে একটি CSR রুট

হ্যাঁ, একটি সার্ভার-মোড প্রকল্প একটি রুট গ্রুপকে ক্লায়েন্ট রাউটারের কাছে হস্তান্তর করতে পারে যখন প্রতিটি পৃষ্ঠা সার্ভার-রেন্ডার করা থাকে। `useCSR = False` রাখুন এবং রুট চিহ্নিত করুন।

একটি `.nexy` পৃষ্ঠায়, `csr = True` কে সামনের বিষয়টিতে রাখুন:

```nexy filename="src/routes/dashboard/index.nexy"
---
csr = True
---
<h1>Dashboard</h1>
```

একটি ফ্রেমওয়ার্ক রুটে, প্রথম লাইন হিসাবে `// @nexy csr` যোগ করুন:

```tsx filename="src/routes/dashboard/index.tsx"
// @nexy csr
export default function Dashboard() {
  return <h1>Dashboard</h1>
}
```

রুট `layout.nexy` এখনও সার্ভার পৃষ্ঠাগুলির জন্য নথির মালিক। একটি চিহ্নিত ফ্রেমওয়ার্ক রুট তার নথির মালিক হিসাবে তার নিজস্ব ডিরেক্টরিতে একটি ফ্রেমওয়ার্ক বিন্যাস ব্যবহার করতে পারে:

```text
src/routes/layout.nexy              document for server pages
src/routes/index.nexy               server page
src/routes/dashboard/layout.tsx     document for the CSR group
src/routes/dashboard/index.tsx      CSR page
```

নেক্সি `meta.json` এবং রুট টেবিলে রুট মোড প্রকাশ করে। ব্রাউজার শুধুমাত্র চিহ্নিত রুটে ক্লায়েন্ট রাউটার বুট করে। Nexy CSR রুট গ্রুপ প্রতি একটি ক্লায়েন্ট এন্ট্রি লিখে, তাই একটি সার্ভার পৃষ্ঠা তার নিজস্ব HTML এবং একটি CSR পৃষ্ঠা হাইড্রেট রাখে। লিংক, অ্যাকশন এবং `useBasePath` উভয় পাশে একই পাবলিক ইউআরএল রাখে।

অসম্ভব-ফাইল চেকগুলি এখনও প্রযোজ্য: `src/routes/` এর অধীনে একটি অচিহ্নিত ক্লায়েন্ট ফাইল প্রত্যাখ্যান করা হয়, একটি সম্পূর্ণ ক্লায়েন্ট প্রকল্প প্রতিটি `.nexy` রুটকে প্রত্যাখ্যান করে এবং একটি `.nexy` পৃষ্ঠা একটি চিহ্নিত CSR রুটের সাথে একটি ডিরেক্টরি ভাগ করতে পারে না। অচিহ্নিত উপাদানগুলি `src/components/` এ সরান।

## যা প্রত্যাখ্যাত

Nexy প্রকল্পটি `nx dev`, `nx start` এবং `nx build` এর আগে পরীক্ষা করে এবং ফাইলগুলির তালিকা দিয়ে থামে:

| মোড | প্রত্যাখ্যাত | বার্তা |
|---|---|---|
| সার্ভার | অচিহ্নিত `.tsx`, `.jsx`, `.vue` বা `.svelte` `src/routes/` এর অধীনে | রুটটিকে `@nexy csr` দিয়ে চিহ্নিত করুন, উপাদানটিকে `src/components/`-এ সরান, অথবা `useCSR = True` সেট করুন |
| সার্ভার | একটি চিহ্নিত সিএসআর রুট হিসাবে একই ডিরেক্টরিতে একটি `.nexy` পৃষ্ঠা | `.nexy` পৃষ্ঠাটি সরান বা একটি `.nexy` পৃষ্ঠা হিসাবে রুটটি লিখুন |
| ক্লায়েন্ট | `src/routes/` এর অধীনে যেকোন `.nexy` ফাইল | ফ্রেমওয়ার্ক উপাদান হিসাবে লিখুন, অথবা সেট `useCSR = False` |
| উভয় | একাধিক ফ্রন্টএন্ড ফ্রেমওয়ার্ক `useFF` | `useFF must configure exactly one frontend framework` |
| ক্লায়েন্ট | `useRouter` (মডুলার রাউটার) | `useCSR requires file-based routing` |
| ক্লায়েন্ট | না `useFF` | `useCSR requires a client framework` |

`_` বা `.` দিয়ে শুরু হওয়া ফাইল এবং ফোল্ডার এই চেক দ্বারা উপেক্ষা করা হয়।

## কোনটা

- **বিষয়বস্তু, বিপণন, ডক্স, SEO-প্রথম সাইট**: দ্বীপের সাথে সার্ভার মোড।
- **সমৃদ্ধ ক্লায়েন্ট নেভিগেশন সহ ড্যাশবোর্ড এবং অ্যাপস**: ক্লায়েন্ট মোড।
- **একটি অ্যাপ-মত বিভাগ সহ একটি বিষয়বস্তু সাইট**: একটি চিহ্নিত CSR রুট গ্রুপ সহ সার্ভার মোড।
- **উপরে একটি ক্লায়েন্ট অ্যাপ সহ একটি Python API**: ক্লায়েন্ট মোড, পৃষ্ঠাগুলির পাশে `.py` হ্যান্ডলার সহ।

## পরবর্তী পদক্ষেপ

- [বিন্যাস ](layouts/README.md)
- [রেন্ডারিং ](../../rendering/README.md)
- [কনফিগারেশন](../../reference/config.md)
