const PLATFORM_STYLES = {
  twitter: "bg-twitter",
  linkedin: "bg-linkedin",
  instagram: "bg-instagram",
  threads: "bg-threads",
};

export default function PostCard({ post }) {
  const badgeClass = PLATFORM_STYLES[post.platform] || "bg-gray-500";
  const formattedDate = new Date(post.date + "T00:00:00").toLocaleDateString(
    undefined,
    { weekday: "short", month: "short", day: "numeric" }
  );

  return (
    <div className="bg-white rounded-xl shadow-sm p-4 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <span
          className={`${badgeClass} text-white text-xs font-semibold uppercase tracking-wide px-2.5 py-1 rounded-full`}
        >
          {post.platform}
        </span>
        <span className="text-xs text-gray-400">{formattedDate}</span>
      </div>
      <p className="text-sm text-gray-800 whitespace-pre-wrap leading-relaxed">
        {post.content}
      </p>
      {post.style_references?.length > 0 && (
        <div className="text-xs text-gray-400 border-t pt-2 mt-auto">
          Styled from {post.style_references.length} past post
          {post.style_references.length > 1 ? "s" : ""}
        </div>
      )}
    </div>
  );
}
