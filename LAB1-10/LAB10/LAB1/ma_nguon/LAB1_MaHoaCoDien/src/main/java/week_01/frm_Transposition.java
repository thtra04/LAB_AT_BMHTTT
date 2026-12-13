package week_01;

public class frm_Transposition extends CipherFormBase {

    public frm_Transposition() {
        super("Transposition Cipher", "MẬT MÃ HOÁN VỊ CỘT (TRANSPOSITION)",
                "2,3,1", "Thứ tự đọc cột, cách nhau dấu phẩy, ví dụ 2,3,1");
        init();
    }

    @Override
    protected void encryptAction() {
        String plaintext = txt_plaintext.getText();
        if (plaintext.isEmpty()) {
            error("Hãy nhập Plaintext trước khi mã hóa.", "Thiếu dữ liệu");
            return;
        }
        try {
            int[] key = TranspositionCipher.parseKey(txt_key.getText());
            txt_ciphertext.setText(TranspositionCipher.encrypt(plaintext, key));
            lbl_status.setText("Đã mã hóa với " + key.length + " cột.");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        }
    }

    @Override
    protected void decryptAction() {
        String ciphertext = txt_ciphertext.getText();
        if (ciphertext.isEmpty()) {
            error("Hãy nhập Ciphertext trước khi giải mã.", "Thiếu dữ liệu");
            return;
        }
        try {
            int[] key = TranspositionCipher.parseKey(txt_key.getText());
            txt_plaintext.setText(TranspositionCipher.decrypt(ciphertext, key));
            lbl_status.setText("Đã giải mã với " + key.length + " cột.");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        }
    }

    @Override
    protected String saveName() {
        return "transposition_ciphertext.txt";
    }
}
