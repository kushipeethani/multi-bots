import './Navbar.css';

function Navbar() {
  return (
    <nav className="navbar">
      <div className="navbar__logo-box">

        <div className="navbar__logo-icon">N</div>

        <div>
          <p className="navbar__brand-label">AI Interview Prep</p>
          <p className="navbar__brand-name">NEXPREP</p>
        </div>

      </div>
      <p className="navbar__version">v1.0 // multi-agent prep</p>

    </nav>
  );
}

export default Navbar;
