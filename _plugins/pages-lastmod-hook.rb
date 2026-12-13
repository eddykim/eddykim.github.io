#!/usr/bin/env ruby
#
# 글이 아닌 문서(도구 _tools, 탭 _tabs)에 git 기록으로 날짜를 붙인다.
#
# 날짜가 없는 컬렉션 문서는 Jekyll 이 빌드 시각(site.time)을 date 로 준다.
# 매일 cron 빌드가 돌므로 사이트맵 lastmod 와 JSON-LD datePublished·dateModified 가
# 날마다 바뀌었고, 늘 바뀌는 lastmod 는 검색엔진이 믿지 않게 된다(2026-12-13 단계 D1).
#
#   date             = 그 파일이 처음 들어간 커밋의 날짜
#   last_modified_at = 그 파일을 마지막으로 바꾼 커밋의 날짜
#
# front matter 에 date 나 last_modified_at 을 적으면 그 값이 이긴다.
# 커밋되지 않은 새 파일은 git 기록이 없어 Jekyll 기본값(빌드 시각)이 남는다.
# CI 는 fetch-depth: 0 으로 전체 기록을 받으므로 같은 값이 나온다.

require "time"

Jekyll::Hooks.register :documents, :post_init do |doc|
  next if doc.collection.label == "posts" # 글은 posts-lastmod-hook.rb 가 맡는다

  path = doc.path
  added = `git log --follow --diff-filter=A --format=%ad --date=iso -- "#{path}"`.lines.last
  last  = `git log -1 --format=%ad --date=iso -- "#{path}"`.strip

  doc.data["date"] = Time.parse(added.strip) if added && !added.strip.empty?
  doc.data["last_modified_at"] = last unless last.empty?
end
