import PostCard from "./PostCard.jsx";

export default function CalendarView({ posts }) {
  if (!posts || posts.length === 0) return null;

  return (
    <div className="max-w-5xl mx-auto mt-10">
      <h2 className="text-lg font-semibold text-gray-800 mb-4">
        Your content calendar
      </h2>
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {posts.map((post, i) => (
          <PostCard key={`${post.date}-${post.platform}-${i}`} post={post} />
        ))}
      </div>
    </div>
  );
}
