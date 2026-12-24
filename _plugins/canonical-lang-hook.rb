#!/usr/bin/env ruby
#
# 영문(/en/) 페이지의 대표 주소에 언어 접두사를 넣는다.
#
# jekyll-seo-tag 는 canonical, og:url, JSON-LD url 을 모두 page.url 로 만드는데 이 값에는 /en 이 없다.
# polyglot 은 렌더링이 끝난 뒤 href="..." 만 정규식으로 고친다. 그래서 og:url 과 JSON-LD 는 늘
# 한국어 주소로 남았고, 짝이 없는 영문 카테고리·태그는 구글이 없는 주소를 읽어 404 로 보고했다
# (2026-12-24 Search Console, /categories/tem-imaging/). canonical 도 일부 페이지에서 정규식이 빗나갔다.
#
# 렌더링 전에 canonical_url 을 정해 두면 seo-tag 가 세 곳에 같은 값을 쓰고, 이미 /en/ 이 붙은
# 주소라 polyglot 은 다시 고치지 않는다. front matter 에 canonical_url 을 적으면 그 값이 이긴다.

Jekyll::Hooks.register [:pages, :documents], :pre_render do |doc, payload|
  site = doc.site
  next if site.active_lang == site.default_lang
  next unless doc.output_ext == ".html"
  next unless doc.data["canonical_url"].to_s.empty?

  path = doc.url.sub(%r!/index\.html\z!, "/")
  url = "#{site.config["url"]}#{site.config["baseurl"]}/#{site.active_lang}#{path}"
  doc.data["canonical_url"] = url
  # 페이지 정보가 훅보다 먼저 만들어진 경우에도 템플릿이 같은 값을 읽게 한다.
  payload["page"]["canonical_url"] = url if payload["page"].is_a?(Hash)
end
