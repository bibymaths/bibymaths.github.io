#!/usr/bin/env ruby
# Fails the build if curated project data could expose a private source repository.
require "yaml"

projects = YAML.safe_load_file(File.join(__dir__, "..", "data", "projects.yaml"), permitted_classes: [], aliases: false)
errors = []
allowed_visibility = %w[public private].freeze
allowed_tags = ["ODE/PDE", "Bayesian", "Optimization", "Proteomics", "Networks", "HPC", "Workflow"].freeze

projects.each_with_index do |project, index|
  label = project["title"] || "entry #{index + 1}"
  visibility = project["repo_visibility"]
  errors << "#{label}: repo_visibility must be public or private" unless allowed_visibility.include?(visibility)
  errors << "#{label}: private projects must not contain a repo URL" if visibility == "private" && project["repo"]
  errors << "#{label}: public repo URL must use HTTPS" if project["repo"] && !project["repo"].start_with?("https://")
  Array(project["research_tags"]).each { |tag| errors << "#{label}: unsupported research tag #{tag}" unless allowed_tags.include?(tag) }
  %w[id title slug theme summary].each { |key| errors << "#{label}: missing #{key}" if project[key].to_s.strip.empty? }
end

abort(errors.join("\n")) unless errors.empty?
puts "Validated #{projects.length} curated projects; private repository URLs are absent."
