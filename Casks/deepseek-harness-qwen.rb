cask "deepseek-harness-qwen" do
  version "0.4.0-rc.1-qwen.1"
  sha256 "022cd5567a3c10b7a50ba8659bc4e8d0a4b3f1e6b1a838c31afd5c19d88dccf8"

  url "https://github.com/ec-jt/deepseek-harness/releases/download/v#{version}/DeepSeek-Harness-Qwen-#{version}-mac-arm64-adhoc.dmg"
  name "DeepSeek Harness Qwen"
  desc "Desktop agent with local Qwen and native computer use"
  homepage "https://github.com/ec-jt/deepseek-harness"

  livecheck do
    url :url
    regex(/^v(\d+\.\d+\.\d+(?:-rc\.\d+)?-qwen\.\d+)$/i)
    strategy :github_releases do |releases, regex|
      releases.filter_map do |release|
        next if release["draft"]

        version = release["tag_name"]&.[](regex, 1)
        next unless version

        dmg = "DeepSeek-Harness-Qwen-#{version}-mac-arm64-adhoc.dmg"
        names = release.fetch("assets", []).map { |asset| asset["name"] }
        version if names.include?(dmg) && names.include?("#{dmg}.sha256")
      end
    end
  end

  conflicts_with cask: "deepseek-harness"
  depends_on arch: :arm64
  depends_on macos: :sonoma

  app "DeepSeek Harness.app"

  caveats <<~EOS
    This unofficial Apple Silicon build is ad hoc signed and has no Apple notarization.
    The model server runs separately. Settings are in:
      ~/Library/Application Support/DeepSeek Harness/qwen-local/endpoint.json
    For native control, open Plugins → Computer use to request Accessibility
    and Screen Recording for DSH Computer Use Dev. Check again after updates.
  EOS
end
