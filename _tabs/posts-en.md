---
title: Posts
lang: en
lang-exclusive: ["en"]
permalink: /posts/
page_id: posts
icon: fas fa-book-open
order: 2
---

{% assign L = 'en' %}

<link rel="stylesheet" href="/assets/css/landing.css">

{% assign txt = site.data.landing[L] %}

<p class="series-note">{{ txt.series_note }}</p>

{%- assign majors = site.posts | group_by_exp: "p", "p.categories[0]" | sort: "name" -%}
{%- for major in majors %}
<h2 id="cat-{{ forloop.index }}">{{ major.name }}</h2>
{%- assign subs = major.items | group_by_exp: "p", "p.categories[1]" | sort: "name" -%}
{%- for sub in subs %}
<div class="series-group">
  <h3>{{ sub.name | default: major.name }}
    <span class="series-count">{{ sub.items.size }}{{ txt.count_suffix }}</span>
  </h3>
  {%- assign ordered = sub.items | sort: "date" %}
  <ol class="series-list">
    {%- for post in ordered %}
    <li>
      <a href="{{ post.url | relative_url }}">{{ post.title }}</a>
      <span class="series-date">{{ post.date | date: '%Y-%m-%d' }}</span>
    </li>
    {%- endfor %}
  </ol>
</div>
{%- endfor %}
{%- endfor %}
