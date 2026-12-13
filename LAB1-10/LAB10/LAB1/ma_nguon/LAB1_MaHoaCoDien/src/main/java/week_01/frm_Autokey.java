package week_01;

public class frm_Autokey extends CipherFormBase {

    public frm_Autokey() {
        super("Autokey Cipher", "MẬT MÃ AUTOKEY", "KEY", "Khóa mồi chỉ gồm chữ A-Z, ví dụ KEY");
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
            String key = txt_key.getText().trim();
            txt_ciphertext.setText(AutokeyCipher.encrypt(plaintext, key));
            lbl_status.setText("Đã mã hóa Autokey với khóa mồi " + key + ".");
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
            String key = txt_key.getText().trim();
            txt_plaintext.setText(AutokeyCipher.decrypt(ciphertext, key));
            lbl_status.setText("Đã giải mã Autokey với khóa mồi " + key + ".");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        }
    }

    @Override
    protected String saveName() {
        return "autokey_ciphertext.txt";
    }
}
