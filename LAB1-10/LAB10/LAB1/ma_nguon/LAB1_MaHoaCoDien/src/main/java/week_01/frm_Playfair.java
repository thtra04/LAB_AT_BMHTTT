package week_01;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.FlowLayout;
import javax.swing.JButton;
import javax.swing.JComponent;
import javax.swing.JLabel;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;

public class frm_Playfair extends CipherFormBase {

    private final JTextArea txt_matrix = new JTextArea(5, 9);
    private final JButton btn_matrix = new JButton("Generate Key Matrix");

    public frm_Playfair() {
        super("Playfair Cipher", "MẬT MÃ PLAYFAIR", "KEYWORD", "Chỉ gồm chữ A-Z, ví dụ KEYWORD");
        init();
    }

    @Override
    protected JComponent extraComponent() {
        txt_matrix.setEditable(false);
        txt_matrix.setLineWrap(false);
        txt_matrix.setFont(new Font("Monospaced", Font.BOLD, 14));
        JScrollPane sp = new JScrollPane(txt_matrix);
        sp.setPreferredSize(new Dimension(180, 112));
        JPanel panel = new JPanel(new FlowLayout(FlowLayout.LEFT, 10, 0));
        panel.add(new JLabel("Key Matrix:"));
        panel.add(sp);
        panel.add(btn_matrix);
        btn_matrix.addActionListener(e -> matrixAction());
        return panel;
    }

    private void matrixAction() {
        try {
            txt_matrix.setText(PlayfairCipher.getKeyMatrix(txt_key.getText()));
            txt_matrix.setCaretPosition(0);
            lbl_status.setText("Đã tạo ma trận khóa 5x5 (I và J dùng chung ô).");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Khóa không hợp lệ");
        }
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
            txt_ciphertext.setText(PlayfairCipher.encrypt(plaintext, key));
            lbl_status.setText("Đã mã hóa Playfair (bỏ dấu cách, J -> I, chèn X).");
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
            txt_plaintext.setText(PlayfairCipher.decrypt(ciphertext, key));
            lbl_status.setText("Đã giải mã Playfair (còn ký tự đệm X).");
        } catch (IllegalArgumentException ex) {
            error(ex.getMessage(), "Dữ liệu không hợp lệ");
        }
    }

    @Override
    protected String saveName() {
        return "playfair_ciphertext.txt";
    }
}
