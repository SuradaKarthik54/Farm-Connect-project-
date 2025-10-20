import { useNavigate } from "react-router-dom";
import { Button } from "../components/ui/button";
import { Sprout, ShoppingBasket, Bell, Users, MapPin, Calendar } from "lucide-react";

const LandingPage = ({ user, onLogout }) => {
  const navigate = useNavigate();

  const handleGetStarted = () => {
    if (user) {
      navigate(user.role === 'farmer' ? '/farmer' : '/consumer');
    } else {
      navigate('/auth');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 via-emerald-50 to-teal-50">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-md border-b border-green-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center gap-2">
              <Sprout className="w-8 h-8 text-green-600" />
              <span className="text-2xl font-bold text-green-800">FarmConnect</span>
            </div>
            <div className="flex items-center gap-4">
              {user ? (
                <>
                  <Button 
                    variant="ghost" 
                    onClick={() => navigate(user.role === 'farmer' ? '/farmer' : '/consumer')}
                    data-testid="dashboard-nav-button"
                  >
                    Dashboard
                  </Button>
                  <Button variant="outline" onClick={onLogout} data-testid="logout-nav-button">
                    Logout
                  </Button>
                </>
              ) : (
                <Button onClick={() => navigate('/auth')} data-testid="login-nav-button">
                  Login
                </Button>
              )}
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="pt-32 pb-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <div className="text-center max-w-3xl mx-auto">
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-bold text-green-900 mb-6" data-testid="hero-title">
              Fresh From Farm to Your Table
            </h1>
            <p className="text-lg sm:text-xl text-green-700 mb-8" data-testid="hero-subtitle">
              Connecting local farmers with conscious consumers. Buy fresh, seasonal produce directly from the source.
            </p>
            <Button 
              size="lg" 
              className="bg-green-600 hover:bg-green-700 text-white px-8 py-6 text-lg rounded-full shadow-lg hover:shadow-xl"
              onClick={handleGetStarted}
              data-testid="get-started-button"
            >
              Get Started
            </Button>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-white/60">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl sm:text-4xl font-bold text-center text-green-900 mb-16" data-testid="features-title">
            Why Choose FarmConnect?
          </h2>
          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition-shadow" data-testid="feature-card-farmers">
              <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mb-6">
                <Sprout className="w-8 h-8 text-green-600" />
              </div>
              <h3 className="text-xl font-bold text-green-900 mb-3">For Farmers</h3>
              <p className="text-green-700">
                List your seasonal crops, reach more customers, and receive instant booking alerts via email and in-app notifications.
              </p>
            </div>

            <div className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition-shadow" data-testid="feature-card-consumers">
              <div className="w-16 h-16 bg-emerald-100 rounded-full flex items-center justify-center mb-6">
                <ShoppingBasket className="w-8 h-8 text-emerald-600" />
              </div>
              <h3 className="text-xl font-bold text-green-900 mb-3">For Consumers</h3>
              <p className="text-green-700">
                Browse fresh, local produce, pre-book your favorites, and get notified when your orders are ready.
              </p>
            </div>

            <div className="bg-white rounded-2xl p-8 shadow-lg hover:shadow-xl transition-shadow" data-testid="feature-card-direct">
              <div className="w-16 h-16 bg-teal-100 rounded-full flex items-center justify-center mb-6">
                <Users className="w-8 h-8 text-teal-600" />
              </div>
              <h3 className="text-xl font-bold text-green-900 mb-3">Direct Connection</h3>
              <p className="text-green-700">
                No middlemen. Connect directly with farmers, support local agriculture, and enjoy the freshest produce.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto">
          <h2 className="text-3xl sm:text-4xl font-bold text-center text-green-900 mb-16" data-testid="how-it-works-title">
            How It Works
          </h2>
          <div className="grid md:grid-cols-4 gap-8">
            <div className="text-center" data-testid="step-1">
              <div className="w-20 h-20 bg-green-600 rounded-full flex items-center justify-center mx-auto mb-6">
                <span className="text-3xl font-bold text-white">1</span>
              </div>
              <h3 className="text-lg font-bold text-green-900 mb-2">Sign Up</h3>
              <p className="text-green-700">Create your account as a farmer or consumer</p>
            </div>

            <div className="text-center" data-testid="step-2">
              <div className="w-20 h-20 bg-emerald-600 rounded-full flex items-center justify-center mx-auto mb-6">
                <span className="text-3xl font-bold text-white">2</span>
              </div>
              <h3 className="text-lg font-bold text-green-900 mb-2">List or Browse</h3>
              <p className="text-green-700">Farmers list crops, consumers browse available produce</p>
            </div>

            <div className="text-center" data-testid="step-3">
              <div className="w-20 h-20 bg-teal-600 rounded-full flex items-center justify-center mx-auto mb-6">
                <span className="text-3xl font-bold text-white">3</span>
              </div>
              <h3 className="text-lg font-bold text-green-900 mb-2">Pre-Book</h3>
              <p className="text-green-700">Consumers pre-book their desired quantity</p>
            </div>

            <div className="text-center" data-testid="step-4">
              <div className="w-20 h-20 bg-green-700 rounded-full flex items-center justify-center mx-auto mb-6">
                <span className="text-3xl font-bold text-white">4</span>
              </div>
              <h3 className="text-lg font-bold text-green-900 mb-2">Get Notified</h3>
              <p className="text-green-700">Receive alerts and connect directly</p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 px-4 sm:px-6 lg:px-8 bg-gradient-to-r from-green-600 to-emerald-600">
        <div className="max-w-4xl mx-auto text-center">
          <h2 className="text-3xl sm:text-4xl font-bold text-white mb-6" data-testid="cta-title">
            Ready to Connect?
          </h2>
          <p className="text-xl text-green-50 mb-8">
            Join our community of farmers and consumers today
          </p>
          <Button 
            size="lg" 
            className="bg-white text-green-600 hover:bg-green-50 px-8 py-6 text-lg rounded-full shadow-lg hover:shadow-xl"
            onClick={handleGetStarted}
            data-testid="cta-button"
          >
            Get Started Now
          </Button>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-green-900 text-white py-12 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto text-center">
          <div className="flex items-center justify-center gap-2 mb-4">
            <Sprout className="w-8 h-8" />
            <span className="text-2xl font-bold">FarmConnect</span>
          </div>
          <p className="text-green-200">Connecting communities through fresh, local produce</p>
          <p className="text-green-300 mt-4 text-sm">© 2025 FarmConnect. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;