package week_02;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Bai 2.6 nang cao 01 - AES-256 che do CTR. */
public class frm_AES_CTR extends JFrame {

    private final JTextArea txt_plaintext = new JTextArea(3, 44);
    private final JTextField txt_key = new JTextField(34);
    private final JButton btn_genkey = new JButton("Generate Key");
    private final JTextField txt_nonce = new JTextField(34);
    private final JButton btn_gennonce = new JButton("Generate Nonce");
    private final JTextArea txt_ciphertext = new JTextArea(3, 44);
    private final JButton btn_encrypt = new JButton("Encrypt");
    private final JButton btn_decrypt = new JButton("Decrypt");
    private final JButton btn_save = new JButton("Save File");
    private final JButton btn_open = new JButton("Open File");
    private final JLabel lbl_status = new JLabel("Sẵn sàng.");

    public frm_AES_CTR() {
        setTitle("AES-CTR Cipher");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        txt_plaintext.setLineWrap(true);
        txt_plaintext.setWrapStyleWord(true);
        txt_ciphertext.setLineWrap(true);
        txt_ciphertext.setWrapStyleWord(true);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_genkey.addActionListener(e -> {
            txt_key.setText(AESCTRCipher.newKey());
            lbl_status.setText("Đã tạo khóa ngẫu nhiên 256 bit.");
        });
        btn_gennonce.addActionListener(e -> {
            txt_nonce.setText(AESCTRCipher.newNonce());
            lbl_status.setText("Đã tạo nonce ngẫu nhiên 96 bit. Mỗi lần mã hóa nên tạo nonce mới.");
        });
        btn_encrypt.addActionListener(e -> encryptAction());
        btn_decrypt.addActionListener(e -> decryptAction());
        btn_save.addActionListener(e -> saveAction());
        btn_open.addActionListener(e -> openAction());
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(14, 16, 14, 16));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 5, 5, 5);
        g.anchor = GridBagConstraints.WEST;
        g.fill = GridBagConstraints.HORIZONTAL;
        int row = 0;

        JLabel title = new JLabel("BÀI NÂNG CAO 01 - AES-256 CHẾ ĐỘ CTR");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(title, g);
        row++;

        g.gridwidth = 1; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Plaintext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp1 = new JScrollPane(txt_plaintext);
        sp1.setPreferredSize(new Dimension(560, 70));
        root.add(sp1, g);
        row++;

        row = addKeyRow(root, g, row, "Key (Base64):", txt_key, btn_genkey);
        row = addKeyRow(root, g, row, "Nonce (Base64):", txt_nonce, btn_gennonce);

        g.gridwidth = 1; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Ciphertext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp2 = new JScrollPane(txt_ciphertext);
        sp2.setPreferredSize(new Dimension(560, 70));
        root.add(sp2, g);
        row++;

        JPanel buttons = new JPanel();
        buttons.add(btn_encrypt);
        buttons.add(btn_decrypt);
        buttons.add(btn_save);
        buttons.add(btn_open);
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        g.fill = GridBagConstraints.NONE; g.anchor = GridBagConstraints.CENTER;
        root.add(buttons, g);
        row++;

        g.fill = GridBagConstraints.HORIZONTAL; g.anchor = GridBagConstraints.WEST;
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private int addKeyRow(JPanel root, GridBagConstraints g, int row, String label, JTextField field, JButton btn) {
        g.gridwidth = 1; g.weightx = 0; g.fill = GridBagConstraints.HORIZONTAL;
        g.gridx = 0; g.gridy = row; root.add(new JLabel(label), g);
        JPanel p = new JPanel(new GridBagLayout());
        GridBagConstraints pg = new GridBagConstraints();
        pg.insets = new Insets(0, 0, 0, 8); pg.anchor = GridBagConstraints.WEST;
        pg.gridx = 0; pg.weightx = 1; pg.fill = GridBagConstraints.HORIZONTAL;
        field.setPreferredSize(new Dimension(420, 28)); p.add(field, pg);
        pg.gridx = 1; pg.weightx = 0; pg.fill = GridBagConstraints.NONE; p.add(btn, pg);
        g.gridx = 1; g.gridy = row; g.weightx = 1; root.add(p, g);
        return row + 1;
    }

    private void encryptAction() {
        String plaintext = txt_plaintext.getText();
        if (plaintext.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Hãy nhập Plaintext trước khi mã hóa.");
            return;
        }
        try {
            String ciphertext = AESCTRCipher.encrypt(plaintext, txt_key.getText(), txt_nonce.getText());
            txt_ciphertext.setText(ciphertext);
            lbl_status.setText("<html>Đã mã hóa AES-CTR. " + HistoryDao.tryInsert("AES-CTR", "ENCRYPT", null,
                    plaintext.length(), ciphertext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "Mã hóa thất bại:\n" + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void decryptAction() {
        String ciphertext = txt_ciphertext.getText();
        if (ciphertext.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Hãy nhập Ciphertext trước khi giải mã.");
            return;
        }
        try {
            String plaintext = AESCTRCipher.decrypt(ciphertext, txt_key.getText(), txt_nonce.getText());
            txt_plaintext.setText(plaintext);
            lbl_status.setText("<html>Đã giải mã AES-CTR. " + HistoryDao.tryInsert("AES-CTR", "DECRYPT", null,
                    ciphertext.length(), plaintext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "Giải mã thất bại: sai Key hoặc bản mã bị sửa.\n" + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void saveAction() {
        if (txt_ciphertext.getText().isBlank()) {
            JOptionPane.showMessageDialog(this, "Chưa có bản mã để lưu.");
            return;
        }
        String content = AESCTRCipher.toFile(txt_nonce.getText(), txt_ciphertext.getText());
        String path = FileTextIO.saveString(this, content, "aes_ctr_ciphertext.txt");
        if (path != null) {
            lbl_status.setText("Đã lưu nonce + bản mã (không lưu Key) vào: " + path);
        }
    }

    private void openAction() {
        String content = FileTextIO.openString(this);
        if (content == null) {
            return;
        }
        try {
            String[] parts = AESCTRCipher.fromFile(content);
            txt_nonce.setText(parts[0]);
            txt_ciphertext.setText(parts[1]);
            lbl_status.setText("Đã mở tệp. Nhập đúng Key rồi bấm Decrypt.");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Tệp không hợp lệ", JOptionPane.ERROR_MESSAGE);
        }
    }
}
