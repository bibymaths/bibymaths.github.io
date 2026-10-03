#!/usr/bin/env ruby
require "yaml"
require "date"
ROOT = File.expand_path("..", __dir__)
errors = []
projects = YAML.safe_load_file(File.join(ROOT, "data/projects.yaml"), aliases: false)
outputs = YAML.safe_load_file(File.join(ROOT, "data/outputs.yaml"), aliases: false)
conferences = YAML.safe_load_file(File.join(ROOT, "data/conferences.yaml"), permitted_classes: [Date], aliases: false).fetch("conferences", [])
conference_outputs = YAML.safe_load_file(File.join(ROOT, "data/conference_outputs.yaml"), aliases: false).fetch("outputs", [])

def unique_ids(items, label, errors)
  ids = items.map { |item| item["id"] }
  errors << "#{label}: every entity requires a stable id" if ids.any? { |id| id.to_s.empty? }
  errors << "#{label}: duplicate ids" unless ids.compact.uniq.length == ids.compact.length
  ids.compact
end
project_ids = unique_ids(projects, "projects", errors)
output_ids = unique_ids(outputs, "outputs", errors)
conference_ids = unique_ids(conferences, "conferences", errors)
unique_ids(conference_outputs, "conference outputs", errors)
slugs = projects.map { |project| project["slug"] }
errors << "projects: duplicate canonical slugs" unless slugs.uniq.length == slugs.length
detail_urls = projects.filter_map { |project| project["detail_url"] }
errors << "projects: duplicate detail URLs" unless detail_urls.uniq.length == detail_urls.length
projects.each do |project|
  next unless project["detail_url"]
  dossier = File.join(ROOT, "content", project["detail_url"].sub(%r{^/}, ""), "index.md")
  errors << "#{project["id"]}: detail page does not exist" unless File.file?(dossier)
end
canonical_outputs = outputs.filter_map { |output| output["canonical"] }
errors << "outputs: duplicate canonical URLs" unless canonical_outputs.uniq.length == canonical_outputs.length
outputs.each { |output| errors << "#{output["id"]}: unknown project #{output["project"]}" if output["project"] && !project_ids.include?(output["project"]) }
conference_outputs.each do |output|
  errors << "#{output["id"]}: unknown conference #{output["conference"]}" if output["conference"] && !conference_ids.include?(output["conference"])
  if output["file"]
    file = File.join(ROOT, "static", "presentations", output["file"])
    errors << "#{output["id"]}: presentation file does not exist" unless File.file?(file)
  end
end

def front_matter(path)
  text = File.read(path)
  return {} unless text.start_with?("---\n")
  YAML.safe_load(text.split("---\n", 3)[1], permitted_classes: [Date, Time], aliases: false) || {}
end
Dir[File.join(ROOT, "content", "**", "*.md")].each do |path|
  metadata = front_matter(path)
  label = path.delete_prefix(ROOT + "/")
  Array(metadata["related_projects"]).each { |id| errors << "#{label}: unknown related project #{id}" unless project_ids.include?(id) }
  Array(metadata["related_publications"]).each { |id| errors << "#{label}: unknown related publication #{id}" unless output_ids.include?(id) }
  related_conferences = Array(metadata["related_conferences"])
  related_conferences << metadata["conference"] if metadata["conference"]
  related_conferences.compact.each { |id| errors << "#{label}: unknown conference #{id}" unless conference_ids.include?(id) }
  errors << "#{label}: unknown project_id #{metadata["project_id"]}" if metadata["project_id"] && !project_ids.include?(metadata["project_id"])
  errors << "#{label}: unknown output_id #{metadata["output_id"]}" if metadata["output_id"] && !output_ids.include?(metadata["output_id"])
end
abort(errors.join("\n")) unless errors.empty?
puts "Validated stable IDs and relationships for #{project_ids.length} projects, #{output_ids.length} outputs, and #{conference_ids.length} conferences."
