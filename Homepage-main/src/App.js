import { useState } from 'react';
import './index.css';

import Background from './components/Background/Background';
import Navbar from './components/Navbar/Navbar';
import Hero from './components/Hero/Hero';
import Modal from './components/Modal/Modal';
import PracticeMode from './components/PracticeMode/PracticeMode';

function App() {
  const [selectedMode, setSelectedMode] = useState(null);

  function handleModeSelect(modeName) {
    setSelectedMode(modeName);
  }

  function handleCloseModal() {
    setSelectedMode(null);
  }

  return (
    <div>
      {selectedMode === 'practice' || selectedMode === 'simulation' ? (
        <PracticeMode mode={selectedMode} onBack={handleCloseModal} />
      ) : (
        <>
          <Background />
          <Navbar />
          <Hero onModeSelect={handleModeSelect} />
          <Modal mode={selectedMode} onClose={handleCloseModal} />
        </>
      )}
    </div>
  );
}

export default App;
