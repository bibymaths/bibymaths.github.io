#!/usr/bin/env ruby
require "date"
require "yaml"

root = File.expand_path("..", __dir__)
errors = []

conference_data = YAML.safe_load_file(File.join(root, "data", "conferences.yaml"), permitted_classes: [Date], aliases: false)
conferences = conference_data.fetch("conferences", [])
sections = %w[upcoming submitted attended].freeze
statuses = ["Planning to attend", "Registered", "Abstract submitted", "Accepted", "Presenting", "Attended"].freeze
private_travel_fields = %w[booking_reference ticket_number hotel flight itinerary portal_credentials invitation_link].freeze

conferences.each_with_index do |event, index|
  label = event["name"] || "conference entry #{index + 1}"
  %w[id name start_date city country status section notes].each { |field| errors << "#{label}: missing #{field}" if event[field].to_s.strip.empty? }
  errors << "#{label}: unsupported section" unless sections.include?(event["section"])
  errors << "#{label}: unsupported status" unless statuses.include?(event["status"])
  begin
    start_date = Date.parse(event["start_date"].to_s)
    end_date = event["end_date"] ? Date.parse(event["end_date"].to_s) : start_date
    errors << "#{label}: end_date precedes start_date" if end_date < start_date
  rescue Date::Error
    errors << "#{label}: invalid ISO date"
  end
  errors << "#{label}: attended entries must use Attended status" if event["section"] == "attended" && event["status"] != "Attended"
  errors << "#{label}: upcoming/submitted entries cannot use Attended status" if event["section"] != "attended" && event["status"] == "Attended"
  errors << "#{label}: conference_url must use HTTPS" if event["conference_url"] && !event["conference_url"].start_with?("https://")
  private_travel_fields.each { |field| errors << "#{label}: private travel field #{field} is not allowed" if event.key?(field) }
end

network = YAML.safe_load_file(File.join(root, "data", "research_network.yaml"), permitted_classes: [], aliases: false)
center = network.fetch("center")
people = network.fetch("people", [])
relationships = network.fetch("relationships", [])
ids = [center["id"], *people.map { |person| person["id"] }]
errors << "research network: duplicate node IDs" unless ids.compact.uniq.length == ids.compact.length
if center["image_asset"]
  image_path = File.join(root, "assets", center["image_asset"])
  errors << "research network: center asset does not exist" unless File.file?(image_path)
else
  errors << "research network: center image_asset is required"
end
people.each do |person|
  next unless person["image"]
  image_path = File.join(root, "static", person["image"].sub(%r{^/}, ""))
  errors << "#{person["name"]}: local image does not exist" unless person["image"].start_with?("/") && File.file?(image_path)
end
relationships.each_with_index do |relationship, index|
  errors << "relationship #{index + 1}: unknown source" unless ids.include?(relationship["source"])
  errors << "relationship #{index + 1}: unknown target" unless ids.include?(relationship["target"])
  errors << "relationship #{index + 1}: missing label" if relationship["label"].to_s.strip.empty?
end

abort(errors.join("\n")) unless errors.empty?
puts "Validated #{conferences.length} public conference entries and #{people.length} confirmed research-network people."
