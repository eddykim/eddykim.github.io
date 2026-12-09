---
title: Tools
lang: en
lang-exclusive: ["en"]
permalink: /tools/
page_id: tools
icon: fas fa-sliders
order: 1
---

{% assign L = 'en' %}

<link rel="stylesheet" href="/assets/css/landing.css">

{% assign txt = site.data.landing[L] %}

{{ txt.tools_blurb }}

<ul class="tool-list">
{%- for tool in site.data.tools %}
  <li>
    <h3 class="tool-card-title">
      {%- if tool.url -%}
        <a href="{{ tool.url | relative_url }}">{{ tool.title[L] }}</a>
      {%- else -%}
        {{ tool.title[L] }} <span class="tool-card-tag">{{ txt.tool_planned }}</span>
      {%- endif -%}
    </h3>
    <p class="tool-card-blurb">{{ tool.blurb[L] }}</p>
    {%- comment -%}
      관련 글은 먼저 찾아서 날짜순으로 세운다. 예약 발행이라 아직 게시되지 않은 글은
      site.posts 에 없으므로, 걸러낸 뒤 하나도 남지 않으면 줄 자체를 내지 않는다.
    {%- endcomment -%}
    {%- assign rel = site.posts | where_exp: "p", "tool.related contains p.url" | sort: "date" -%}
    {%- if rel.size > 0 %}
    <p class="series-note">{{ txt.related_label }}
      {%- for post in rel %} <a href="{{ post.url | relative_url }}">{{ post.title | split: ' — ' | first }}</a>{% unless forloop.last %} ·{% endunless %}{% endfor -%}
    </p>
    {%- endif %}
  </li>
{%- endfor %}
</ul>
