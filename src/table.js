const dialog = document.querySelector('dialog');
const preview = dialog.querySelector('section');
const pin = dialog.querySelector('.pin');
let pinned;
document.querySelectorAll('.zoom').forEach(button => {
  button.onclick = () => {
    const tile = button.closest('.entry').querySelector('.tile');
    preview.replaceChildren(tile.cloneNode(true));
    if (pinned && pinned !== tile) preview.prepend(pinned.cloneNode(true));
    pin.textContent = pinned ? '固定を解除' : '固定して次の札と比較';
    pin.onclick = () => {
      pinned = pinned ? null : tile;
      dialog.close();
    };
    dialog.showModal();
  };
});
