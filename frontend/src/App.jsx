import { useState } from "react";
import GenerateForm from "./components/GenerateForm.jsx";
import CalendarView from "./components/CalendarView.jsx";
import { generateCalendar } from "./api.js";

export default function App() {
  const [posts, setPosts] = useState([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleGenerate = async (formValues) => {
    setIsLoading(true);
    setError(null);
    try {
      const calendar = await generateCalendar(formValues);
      setPosts(calendar);
    } catch (err) {
      setError(err.message || "Something went wrong. Please try again.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="min-h-screen py-12 px-4">
      <header className="text-center mb-10">
        <h1 className="text-3xl font-bold text-gray-900">BrandMind AI</h1>
        <p className="text-gray-500 mt-2">
          Turn a blog post or transcript into a styled content calendar
        </p>
      </header>

      <GenerateForm onGenerate={handleGenerate} isLoading={isLoading} />

      {error && (
        <div className="max-w-2xl mx-auto mt-4 bg-red-50 border border-red-200 text-red-700 text-sm rounded-lg p-3">
          {error}
        </div>
      )}

      <CalendarView posts={posts} />
    </div>
  );
}
