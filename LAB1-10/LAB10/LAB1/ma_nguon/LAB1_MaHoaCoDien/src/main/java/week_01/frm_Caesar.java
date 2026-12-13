package week_01;

public class frm_Caesar extends CipherFormBase {

    public frm_Caesar() {
        super("Caesar Cipher", "MẬT MÃ CAESAR", "3", "Số nguyên, ví dụ 3");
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
            int key = Integer.parseInt(txt_key.getText().trim());
            txt_ciphertext.setText(CaesarCipher.encrypt(plaintext, key));
            lbl_status.setText("Đã mã hóa với khóa k = " + key + ".");
        } catch (NumberFormatException ex) {
            error("Khóa Caesar phải là số nguyên, ví dụ 3.", "Khóa không hợp lệ");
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
            int key = Integer.parseInt(txt_key.getText().trim());
            txt_plaintext.setText(CaesarCipher.decrypt(ciphertext, key));
            lbl_status.setText("Đã giải mã với khóa k = " + key + ".");
        } catch (NumberFormatException ex) {
            error("Khóa Caesar phải là số nguyên, ví dụ 3.", "Khóa không hợp lệ");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        }
    }

    @Override
    protected String saveName() {
        return "caesar_ciphertext.txt";
    }
}
