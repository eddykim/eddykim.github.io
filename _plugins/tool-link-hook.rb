#!/usr/bin/env ruby
#
# 글에서 도구로 가는 길 (2026-12-14 운영 개선 단계 E).
#
# _data/tools.yml 의 공개 도구(status: public)마다 `in_posts` 에 적힌 글이면, 그 글 본문의
# 첫 `## ` 줄 바로 앞(도입 끝)에 도구로 가는 한 줄을 넣는다. 글 파일(_posts/*.md)은 고치지 않고
# 테마 레이아웃도 복사하지 않는다. 상자 없이 본문과 같은 문단 한 줄이고, 테마의 옅은 글자색을 쓴다.
#
# 한국어판과 영문판은 같은 URL(/posts/<slug>/)로 짝을 이루므로 글의 lang 으로 문구와 링크를 고른다.
# 영문판 링크에는 /en 을 직접 붙인다(이 저장소의 다른 영문 파일과 같은 방식).

require "cgi"

module ToolLink
  TEXT = {
    "ko" => {
      with_example: "%{tool}에서 이 글의 예(%{example})를 바로 열어 값을 바꿔 볼 수 있다.",
      plain: "이 글의 식은 %{tool}로 브라우저에서 바로 계산해 볼 수 있다.",
    },
    "en" => {
      with_example: "Open this post's example (%{example}) in the %{tool} and change the values.",
      plain: "The formulas in this post can be computed right in the browser with the %{tool}.",
    },
  }.freeze

  module_function

  def line_for(post, site)
    lang = post.data["lang"] || site.config["default_lang"] || "ko"
    lang = "ko" unless TEXT.key?(lang)
    tools = site.data["tools"] || []
    tools.each do |tool|
      next unless tool["status"] == "public"

      entry = (tool["in_posts"] || []).find { |e| e["post"] == post.url }
      next unless entry

      prefix = lang == "ko" ? "" : "/#{lang}"
      href = "#{prefix}#{tool['url']}"
      href += "?#{entry['query']}" if entry["query"] && !entry["query"].empty?
      name = CGI.escapeHTML(tool.dig("title", lang).to_s)
      link = %(<a href="#{CGI.escapeHTML(href)}">#{name}</a>)
      example = entry.dig("example", lang)
      sentence = if example
                   format(TEXT[lang][:with_example], tool: link, example: CGI.escapeHTML(example))
                 else
                   format(TEXT[lang][:plain], tool: link)
                 end
      icon = %(<i class="#{tool['icon'] || 'fas fa-calculator'} me-1" aria-hidden="true"></i>)
      return %(<p class="tool-link" style="color: var(--text-muted-color);">#{icon}#{sentence}</p>)
    end
    nil
  end
end

Jekyll::Hooks.register :posts, :pre_render do |post, _payload|
  line = ToolLink.line_for(post, post.site)
  next unless line

  # 첫 소제목 앞에 넣는다. 소제목이 없으면 본문 맨 앞.
  idx = post.content =~ /^## /
  block = "#{line}\n\n"
  post.content = idx ? post.content.dup.insert(idx, block) : block + post.content
end
