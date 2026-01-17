import React, { useState } from "react";

const ImageRetrievalTest = () => {
  const [query, setQuery] = useState("");
  const [images, setImages] = useState([]);
  const [loading, setLoading] = useState(false);

  const handleSearch = async () => {
    setLoading(true);
    try {
      const res = await fetch(`http://localhost:8000/retrieve?query=${encodeURIComponent(query)}`);
      const data = await res.json();
      setImages(data.results || []);
    } catch (err) {
      console.error("Error fetching images:", err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="p-6">
      <div className="flex gap-2 mb-4">
        <input
          type="text"
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          placeholder="Enter a craft or style..."
          className="border p-2 rounded w-full"
        />
        <button
          onClick={handleSearch}
          disabled={loading}
          className="bg-blue-500 text-white px-4 py-2 rounded"
        >
          {loading ? "Searching..." : "Search"}
        </button>
      </div>

      <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
        {images.map((img) => (
          <div key={img.id} className="border rounded overflow-hidden">
            <img
              src={`http://localhost:8000/${img.path}`}
              alt={img.craft}
              className="w-full h-48 object-cover"
            />
            <div className="p-2 text-sm text-gray-700">{img.craft}</div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default ImageRetrievalTest;
