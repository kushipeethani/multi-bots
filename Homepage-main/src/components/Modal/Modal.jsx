import './Modal.css';

function Modal({ mode, onClose }) {

  if (!mode) return null;

  return (
    <div className="modal-backdrop" onClick={onClose}>

      <div className="modal-box" onClick={(e) => e.stopPropagation()}>

        <p className="modal-box__label">MODE SELECTED</p>

        <h2 className="modal-box__title">{mode}</h2>

        <p className="modal-box__text">
          This feature would launch the <strong>{mode}</strong> experience.
          In a full app, this would navigate to the next screen!
        </p>

        <button className="modal-box__btn" onClick={onClose}>
          CLOSE
        </button>

      </div>
    </div>
  );
}

export default Modal;
