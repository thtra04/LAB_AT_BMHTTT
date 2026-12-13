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
import javax.swing.JPasswordField;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Bai 2.3 - MAT MA AES: dang ky, dang nhap va SQL Server. */
public class frm_AES extends JFrame {

    /** Ten nguoi dung da Login thanh cong; null = chua dang nhap. */
    private String currentUser = null;

    private final JTextField txt_username = new JTextField("sinhvien01", 20);
    private final JPasswordField txt_password = new JPasswordField(20);
    private final JButton btn_sql = new JButton("Kết nối SQL Server");
    private final JButton btn_register = new JButton("Register");
    private final JButton btn_login = new JButton("Login");
    private final JTextField txt_ticket = new JTextField(32);
    private final JTextArea txt_plaintext = new JTextArea(3, 44);
    private final JTextField txt_key = new JTextField(24);
    private final JTextArea txt_ciphertext = new JTextArea(3, 44);
    private final JButton btn_encrypt = new JButton("Encrypt");
    private final JButton btn_decrypt = new JButton("Decrypt");
    private final JButton btn_save = new JButton("Save File");
    private final JButton btn_open = new JButton("Open File");
    private final JLabel lbl_status = new JLabel("Sẵn sàng.");

    public frm_AES() {
        setTitle("AES Cipher - Register / Login");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        txt_ticket.setEditable(false);
        txt_plaintext.setLineWrap(true);
        txt_plaintext.setWrapStyleWord(true);
        txt_ciphertext.setLineWrap(true);
        txt_ciphertext.setWrapStyleWord(true);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_sql.addActionListener(e -> new frm_KetNoiSQL().setVisible(true));
        btn_register.addActionListener(e -> registerAction());
        btn_login.addActionListener(e -> loginAction());
        btn_encrypt.addActionListener(e -> encryptAction());
        btn_decrypt.addActionListener(e -> decryptAction());
        btn_save.addActionListener(e -> {
            String path = FileTextIO.saveText(this, txt_ciphertext, "aes_ciphertext.txt");
            if (path != null) {
                lbl_status.setText("Đã lưu tệp: " + path);
            }
        });
        btn_open.addActionListener(e -> {
            String path = FileTextIO.openText(this, txt_ciphertext);
            if (path != null) {
                lbl_status.setText("Đã mở tệp: " + path);
            }
        });
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(14, 16, 14, 16));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 5, 5, 5);
        g.anchor = GridBagConstraints.WEST;
        g.fill = GridBagConstraints.HORIZONTAL;
        int row = 0;

        JLabel title = new JLabel("AES-GCM - ĐĂNG KÝ / ĐĂNG NHẬP (SQL SERVER)");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(title, g);
        row++;

        g.gridwidth = 1; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Username:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        txt_username.setPreferredSize(new Dimension(250, 28));
        root.add(txt_username, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Password:"), g);
        JPanel pwPanel = new JPanel(new GridBagLayout());
        GridBagConstraints pg = new GridBagConstraints();
        pg.insets = new Insets(0, 0, 0, 8); pg.anchor = GridBagConstraints.WEST;
        pg.gridx = 0; txt_password.setPreferredSize(new Dimension(250, 28)); pwPanel.add(txt_password, pg);
        pg.gridx = 1; pwPanel.add(new JLabel("(ít nhất 8 ký tự)"), pg);
        g.gridx = 1; g.gridy = row; g.weightx = 1; root.add(pwPanel, g);
        row++;

        JPanel authBtns = new JPanel();
        authBtns.add(btn_sql);
        authBtns.add(btn_register);
        authBtns.add(btn_login);
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        g.fill = GridBagConstraints.NONE; g.anchor = GridBagConstraints.CENTER;
        root.add(authBtns, g);
        g.fill = GridBagConstraints.HORIZONTAL; g.anchor = GridBagConstraints.WEST; g.gridwidth = 1;
        row++;

        g.gridx = 0; g.gridy = row; g.weightx = 0; root.add(new JLabel("Ticket:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        txt_ticket.setPreferredSize(new Dimension(420, 28));
        root.add(txt_ticket, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Plaintext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp1 = new JScrollPane(txt_plaintext);
        sp1.setPreferredSize(new Dimension(560, 70));
        root.add(sp1, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Key AES:"), g);
        JPanel keyPanel = new JPanel(new GridBagLayout());
        GridBagConstraints kg = new GridBagConstraints();
        kg.insets = new Insets(0, 0, 0, 8); kg.anchor = GridBagConstraints.WEST;
        kg.gridx = 0; txt_key.setPreferredSize(new Dimension(300, 28)); keyPanel.add(txt_key, kg);
        kg.gridx = 1; keyPanel.add(new JLabel("Mật khẩu để tạo khóa AES-256"), kg);
        g.gridx = 1; g.gridy = row; g.weightx = 1; root.add(keyPanel, g);
        row++;

        g.weightx = 0;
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

    private void registerAction() {
        try {
            String user = txt_username.getText().trim();
            UserDao.register(user, txt_password.getPassword());
            HistoryDao.tryInsert("AES", "REGISTER", user, 0, 0);
            lbl_status.setText("Register thành công: " + user + ". Bấm Login để đăng nhập.");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
        } catch (java.sql.SQLException ex) {
            JOptionPane.showMessageDialog(this, "Lỗi SQL Server: " + ex.getMessage(), "Lỗi SQL Server", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void loginAction() {
        try {
            String user = txt_username.getText().trim();
            if (UserDao.login(user, txt_password.getPassword())) {
                currentUser = user;
                txt_ticket.setText(UserDao.newTicket());
                HistoryDao.tryInsert("AES", "LOGIN", user, 0, 0);
                lbl_status.setText("Login thành công: " + user + ". Có thể dùng Encrypt/Decrypt.");
            } else {
                currentUser = null;
                txt_ticket.setText("");
                JOptionPane.showMessageDialog(this, "Sai username hoặc mật khẩu.", "Login thất bại", JOptionPane.ERROR_MESSAGE);
            }
        } catch (java.sql.SQLException ex) {
            JOptionPane.showMessageDialog(this, "Lỗi SQL Server: " + ex.getMessage(), "Lỗi SQL Server", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void encryptAction() {
        if (currentUser == null) {
            JOptionPane.showMessageDialog(this, "Hãy Login trước khi dùng AES.");
            return;
        }
        String plaintext = txt_plaintext.getText();
        if (plaintext.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Hãy nhập Plaintext trước khi mã hóa.");
            return;
        }
        try {
            String ciphertext = AESCipher.encrypt(plaintext, txt_key.getText());
            txt_ciphertext.setText(ciphertext);
            lbl_status.setText("<html>Đã mã hóa AES. " + HistoryDao.tryInsert("AES", "ENCRYPT", currentUser,
                    plaintext.length(), ciphertext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "Mã hóa thất bại:\n" + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void decryptAction() {
        if (currentUser == null) {
            JOptionPane.showMessageDialog(this, "Hãy Login trước khi dùng AES.");
            return;
        }
        String ciphertext = txt_ciphertext.getText();
        if (ciphertext.isEmpty()) {
            JOptionPane.showMessageDialog(this, "Hãy nhập Ciphertext trước khi giải mã.");
            return;
        }
        try {
            String plaintext = AESCipher.decrypt(ciphertext, txt_key.getText());
            txt_plaintext.setText(plaintext);
            lbl_status.setText("<html>Đã giải mã AES. " + HistoryDao.tryInsert("AES", "DECRYPT", currentUser,
                    ciphertext.length(), plaintext.length()) + "</html>");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, "Giải mã thất bại: sai Key hoặc bản mã bị sửa.\n" + ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }
}
