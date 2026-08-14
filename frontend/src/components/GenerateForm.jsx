import { useState } from "react";

const PLATFORM_OPTIONS = ["twitter", "linkedin", "instagram", "threads"];

export default function GenerateForm({ onGenerate, isLoading }) {
  const [sourceText, setSourceText] = useState("");
  const [platforms, setPlatforms] = useState(["twitter", "linkedin"]);
  const [startDate, setStartDate] = useState(
    new Date().toISOString().split("T")[0]
  );
  const [postsPerWeek, setPostsPerWeek] = useState(3);

  const togglePlatform = (platform) => {
    setPlatforms((prev) =>
      prev.includes(platform)
        ? prev.filter((p) => p !== platform)
        : [...prev, platform]
    );
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!sourceText.trim() || platforms.length === 0) return;
    onGenerate({ sourceText, platforms, startDate, postsPerWeek });
  };

  return (
    <form
      onSubmit={handleSubmit}
      className="bg-white rounded-2xl shadow-sm p-6 space-y-5 max-w-2xl mx-auto"
    >
      <div>
        <label className="block text-sm font-semibold text-gray-800 mb-1.5">
          Source content
        </label>
        <textarea
          value={sourceText}
          onChange={(e) => setSourceText(e.target.value)}
          placeholder="Paste your blog post or transcript here..."
          rows={8}
          className="w-full rounded-lg border border-gray-300 p-3 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 resize-y"
        />
      </div>

      <div>
        <label className="block text-sm font-semibold text-gray-800 mb-1.5">
          Platforms
        </label>
        <div className="flex flex-wrap gap-2">
          {PLATFORM_OPTIONS.map((platform) => (
            <button
              type="button"
              key={platform}
              onClick={() => togglePlatform(platform)}
              className={`px-3 py-1.5 rounded-full text-sm font-medium capitalize transition-colors ${
                platforms.includes(platform)
                  ? "bg-gray-900 text-white"
                  : "bg-gray-100 text-gray-600 hover:bg-gray-200"
              }`}
            >
              {platform}
            </button>
          ))}
        </div>
      </div>

      <div className="flex gap-4">
        <div className="flex-1">
          <label className="block text-sm font-semibold text-gray-800 mb-1.5">
            Start date
          </label>
          <input
            type="date"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
            className="w-full rounded-lg border border-gray-300 p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div className="flex-1">
          <label className="block text-sm font-semibold text-gray-800 mb-1.5">
            Posts per week
          </label>
          <input
            type="number"
            min={1}
            max={14}
            value={postsPerWeek}
            onChange={(e) => setPostsPerWeek(Number(e.target.value))}
            className="w-full rounded-lg border border-gray-300 p-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      <button
        type="submit"
        disabled={isLoading || !sourceText.trim() || platforms.length === 0}
        className="w-full bg-gray-900 text-white font-semibold rounded-lg py-3 text-sm hover:bg-gray-700 transition-colors disabled:opacity-40 disabled:cursor-not-allowed"
      >
        {isLoading ? "Generating..." : "Generate content calendar"}
      </button>
    </form>
  );
}
