#!/usr/bin/env ruby
require "cgi"
require "date"
require "fileutils"
require "yaml"
root = File.expand_path("..", __dir__)
out = File.join(root, "static", "images", "social")
FileUtils.mkdir_p(out)
cards = YAML.safe_load_file(File.join(root, "data", "social_cards.yaml"))
Dir[File.join(root, "content", "blog", "*", "index.md")].each do |path|
  body = File.read(path)
  next unless body.start_with?("---\n")
  metadata = YAML.safe_load(body.split("---\n", 3)[1], permitted_classes: [Date, Time], aliases: false) || {}
  next if metadata["draft"]
  cards << { "slug" => "blog-#{File.basename(File.dirname(path))}", "eyebrow" => metadata["type"] || "Blog", "title" => metadata["title"], "subtitle" => metadata["description"] || "Research notes by Abhinav Mishra" }
end
YAML.safe_load_file(File.join(root, "data", "conferences.yaml"), permitted_classes: [Date], aliases: false).fetch("conferences", []).each do |event|
  cards << { "slug" => "conference-#{event["id"]}", "eyebrow" => event["status"], "title" => event["name"], "subtitle" => [event["city"], event["country"]].compact.join(", ") }
end
cards.each do |card|
  esc = ->(value) { CGI.escapeHTML(value.to_s) }
  words = card["title"].split
  lines = words.each_with_object([""]) { |word, acc| (acc.last.length + word.length + 1 <= 31 ? acc.last << (acc.last.empty? ? "" : " ") << word : acc << word) }
  title_lines = lines.first(3).each_with_index.map { |line, index| %(<text x="80" y="#{285 + index * 76}" fill="#f8fafc" font-family="Arial,Helvetica,sans-serif" font-size="64" font-weight="700">#{esc.call(line)}</text>) }.join("\n")
  svg = <<~SVG
    <svg xmlns="http://www.w3.org/2000/svg" width="1200" height="630" viewBox="0 0 1200 630" role="img" aria-labelledby="title desc">
      <title id="title">#{esc.call(card["title"])}</title><desc id="desc">#{esc.call(card["subtitle"])}</desc>
      <rect width="1200" height="630" fill="#0f172a"/>
      <circle cx="1080" cy="90" r="230" fill="#2563eb" opacity=".18"/>
      <circle cx="1050" cy="560" r="320" fill="#38bdf8" opacity=".08"/>
      <path d="M80 104h88" stroke="#7dd3fc" stroke-width="8"/>
      <text x="80" y="165" fill="#7dd3fc" font-family="Arial,Helvetica,sans-serif" font-size="26" font-weight="700" letter-spacing="3">#{esc.call(card["eyebrow"]).upcase}</text>
      #{title_lines}
      <text x="80" y="515" fill="#cbd5e1" font-family="Arial,Helvetica,sans-serif" font-size="30">#{esc.call(card["subtitle"])}</text>
      <text x="80" y="570" fill="#94a3b8" font-family="Arial,Helvetica,sans-serif" font-size="24">bibymaths.github.io · Abhinav Mishra</text>
    </svg>
  SVG
  File.write(File.join(out, "#{card.fetch("slug")}.svg"), svg)
end
puts "Generated #{Dir[File.join(out, "*.svg")].length} social-card SVG sources."
