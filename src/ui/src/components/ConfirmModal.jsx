// Petite modale de confirmation (ex. quitter la partie). Clic sur l'overlay = annuler.
export default function ConfirmModal({ title, message, confirmLabel = 'Confirmer', cancelLabel = 'Annuler', onConfirm, onCancel }) {
  return (
    <div className="overlay" onClick={onCancel}>
      <div className="confirm-modal" onClick={e => e.stopPropagation()}>
        <h2 className="confirm-modal__title">{title}</h2>
        {message && <p className="confirm-modal__msg">{message}</p>}
        <div className="modal__btns">
          <button className="btn btn--ghost" onClick={onCancel}>{cancelLabel}</button>
          <button className="btn btn--danger" onClick={onConfirm}>{confirmLabel}</button>
        </div>
      </div>
    </div>
  )
}
