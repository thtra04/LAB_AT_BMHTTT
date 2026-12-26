package week_02;

/** Bai 2.4 - MAT MA DONG RC4. */
public class frm_RC4 extends CipherFormBase {

    public frm_RC4() {
        super("RC4 Cipher", "MẬT MÃ DÒNG RC4", "Key", "1 - 256 byte; bản mã hiển thị dạng HEX");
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
            String ciphertext = RC4Cipher.encrypt(plaintext, txt_key.getText());
            txt_ciphertext.setText(ciphertext);
            lbl_status.setText("<html>Đã mã hóa RC4. " + HistoryDao.tryInsert("RC4", "ENCRYPT", null,
                    plaintext.length(), ciphertext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        } catch (Exception ex) {
            error("Mã hóa thất bại:\n" + ex.getMessage(), "Lỗi");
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
            String plaintext = RC4Cipher.decrypt(ciphertext, txt_key.getText());
            txt_plaintext.setText(plaintext);
            lbl_status.setText("<html>Đã giải mã RC4. " + HistoryDao.tryInsert("RC4", "DECRYPT", null,
                    ciphertext.length(), plaintext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        } catch (Exception ex) {
            error("Giải mã thất bại: sai Key hoặc bản mã bị sửa.\n" + ex.getMessage(), "Lỗi");
        }
    }

    @Override
    protected String saveName() {
        return "rc4_ciphertext.txt";
    }
}
