package week_05;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.FlowLayout;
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

/** Bài 5.5 - Form băm mật khẩu bằng BCrypt và đăng ký/đăng nhập SQL Server. */
public class frm_BCrypt extends JFrame {

    private final JTextField txt_user = new JTextField("sinhvien01");
    private final JPasswordField txt_password = new JPasswordField();
    private final JButton btn_hash = new JButton("Hash Password");
    private final JButton btn_verify = new JButton("Verify Password");
    private final JTextArea txt_hash = new JTextArea(2, 42);
    private final JButton btn_register = new JButton("Register SQL");
    private final JButton btn_login = new JButton("Login SQL");
    private final JLabel lbl_result = new JLabel("");
    private final JLabel lbl_status = new JLabel("Nhập mật khẩu rồi bấm Hash Password.");

    public frm_BCrypt() {
        setTitle("BCrypt Password | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_hash.addActionListener(e -> btn_hashActionPerformed());
        btn_verify.addActionListener(e -> btn_verifyActionPerformed());
        btn_register.addActionListener(e -> btn_registerActionPerformed());
        btn_login.addActionListener(e -> btn_loginActionPerformed());
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(16, 18, 16, 18));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("BĂM MẬT KHẨU BẰNG BCRYPT");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 3; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(title, g);

        g.gridwidth = 1; g.gridy = 1; g.gridx = 0; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        JLabel lUser = new JLabel("Username:"); lUser.setPreferredSize(new Dimension(100, 22));
        root.add(lUser, g);
        txt_user.setPreferredSize(new Dimension(250, 28));
        g.gridx = 1; root.add(txt_user, g);

        g.gridy = 2; g.gridx = 0;
        root.add(new JLabel("Password:"), g);
        txt_password.setPreferredSize(new Dimension(250, 28));
        g.gridx = 1; root.add(txt_password, g);
        g.gridx = 2; root.add(new JLabel("(ít nhất 8 ký tự)"), g);

        JPanel row1 = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 0));
        btn_hash.setPreferredSize(new Dimension(140, 30));
        btn_verify.setPreferredSize(new Dimension(150, 30));
        row1.add(btn_hash);
        row1.add(btn_verify);
        g.gridx = 1; g.gridy = 3; g.gridwidth = 2; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(row1, g);

        g.gridwidth = 1; g.gridy = 4; g.gridx = 0; g.anchor = GridBagConstraints.NORTHWEST;
        root.add(new JLabel("BCrypt hash:"), g);
        txt_hash.setLineWrap(true);
        txt_hash.setFont(new Font("Monospaced", Font.PLAIN, 12));
        JScrollPane sp = new JScrollPane(txt_hash);
        sp.setPreferredSize(new Dimension(520, 50));
        g.gridx = 1; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.BOTH;
        root.add(sp, g);

        JPanel row2 = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 0));
        btn_register.setPreferredSize(new Dimension(140, 30));
        btn_login.setPreferredSize(new Dimension(150, 30));
        row2.add(btn_register);
        row2.add(btn_login);
        g.gridx = 1; g.gridy = 5; g.gridwidth = 2; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(row2, g);

        g.gridwidth = 1; g.gridy = 6; g.gridx = 0; g.weightx = 0; g.anchor = GridBagConstraints.WEST;
        root.add(new JLabel("Kết quả:"), g);
        lbl_result.setFont(new Font("Segoe UI", Font.BOLD, 20));
        lbl_result.setPreferredSize(new Dimension(420, 38));
        g.gridx = 1; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_result, g);

        lbl_status.setPreferredSize(new Dimension(520, 38));
        g.gridx = 1; g.gridy = 7; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private void btn_hashActionPerformed() {
        String password = new String(txt_password.getPassword());
        try {
            long start = System.currentTimeMillis();
            String hash = BCryptUtil.hash(password);
            txt_hash.setText(hash);
            lbl_result.setText("");
            lbl_status.setText("Băm mất " + (System.currentTimeMillis() - start) + " ms. Bấm lại: chuỗi khác (salt mới).");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(),
                    "Mật khẩu không hợp lệ", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void btn_verifyActionPerformed() {
        String password = new String(txt_password.getPassword());
        try {
            boolean ok = BCryptUtil.verify(password, txt_hash.getText().trim());
            lbl_result.setText(ok ? "ĐÚNG mật khẩu" : "SAI mật khẩu");
            lbl_result.setForeground(ok ? new Color(0, 128, 0) : Color.RED);
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void btn_registerActionPerformed() {
        String password = new String(txt_password.getPassword());
        try {
            UserDao.register(txt_user.getText(), password);
            lbl_result.setText("");
            lbl_status.setText("Đăng ký thành công (SQL Server chỉ lưu chuỗi BCrypt).");
        } catch (IllegalArgumentException ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        } catch (java.sql.SQLException ex) {
            JOptionPane.showMessageDialog(this, "Lỗi SQL Server: " + ex.getMessage(),
                    "Lỗi SQL Server", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void btn_loginActionPerformed() {
        String password = new String(txt_password.getPassword());
        try {
            boolean ok = UserDao.login(txt_user.getText(), password);
            lbl_result.setText(ok ? "ĐĂNG NHẬP THÀNH CÔNG" : "SAI USERNAME/MẬT KHẨU");
            lbl_result.setForeground(ok ? new Color(0, 128, 0) : Color.RED);
        } catch (java.sql.SQLException ex) {
            JOptionPane.showMessageDialog(this, "Lỗi SQL Server: " + ex.getMessage(),
                    "Lỗi SQL Server", JOptionPane.ERROR_MESSAGE);
        }
    }
}
