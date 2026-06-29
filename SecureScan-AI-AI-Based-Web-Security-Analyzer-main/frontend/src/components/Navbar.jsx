import React from 'react';
import { Link } from 'react-router-dom';
import { Shield } from 'lucide-react';

const Navbar = () => {
  return (
    <nav className="bg-gray-900 border-b border-gray-800 sticky top-0 z-50">
      <div className="container mx-auto px-4 py-4 flex items-center justify-between">
        <Link to="/" className="flex items-center gap-3 text-white hover:text-blue-400 transition-colors">
          <Shield className="w-8 h-8 text-blue-500" />
          <span className="text-xl font-bold tracking-wider">SecureScan AI</span>
        </Link>
        <div className="flex items-center gap-6">
          <Link to="/dashboard" className="text-gray-300 hover:text-white font-medium transition-colors">
            Dashboard
          </Link>
        </div>
      </div>
    </nav>
  );
};

export default Navbar;
