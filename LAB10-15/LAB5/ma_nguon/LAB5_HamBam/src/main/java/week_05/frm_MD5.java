package week_05;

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
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Bài 5.1 - Form hàm băm MD5. */
public class frm_MD5 extends JFrame {

    private final JTextArea txt_plaintext = new JTextArea(3, 42);
    private final JButton btn_md5 = new JButton("MD5 Hash");
    private final JTextField txt_hash = new JTextField();
    private final JLabel lbl_status = new JLabel("Nhập văn bản rồi bấm MD5 Hash.");

    public frm_MD5() {
        setTitle("MD5 Hash | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_md5.addActionListener(e -> btn_md5ActionPerformed());
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(16, 18, 16, 18));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("HÀM BĂM MD5");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(title, g);

        g.gridwidth = 1; g.gridy = 1; g.gridx = 0; g.weightx = 0; g.anchor = GridBagConstraints.NORTHWEST;
        JLabel l1 = new JLabel("Plaintext:");
        l1.setPreferredSize(new Dimension(100, 22));
        root.add(l1, g);

        txt_plaintext.setLineWrap(true);
        txt_plaintext.setWrapStyleWord(true);
        JScrollPane sp = new JScrollPane(txt_plaintext);
        sp.setPreferredSize(new Dimension(520, 74));
        g.gridx = 1; g.weightx = 1; g.fill = GridBagConstraints.BOTH;
        root.add(sp, g);

        JPanel btnRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 0, 0));
        btn_md5.setPreferredSize(new Dimension(130, 30));
        btnRow.add(btn_md5);
        JLabel note = new JLabel("   (kết quả: 128 bit = 32 ký tự HEX)");
        btnRow.add(note);
        g.gridx = 1; g.gridy = 2; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(btnRow, g);

        g.gridy = 3; g.gridx = 0; g.weightx = 0; g.anchor = GridBagConstraints.WEST; g.fill = GridBagConstraints.NONE;
        root.add(new JLabel("MD5:"), g);

        txt_hash.setEditable(false);
        txt_hash.setFont(new Font("Monospaced", Font.PLAIN, 13));
        txt_hash.setPreferredSize(new Dimension(520, 28));
        g.gridx = 1; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(txt_hash, g);

        lbl_status.setPreferredSize(new Dimension(520, 38));
        g.gridx = 1; g.gridy = 4; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private void btn_md5ActionPerformed() {
        String text = txt_plaintext.getText();
        try {
            String hash = MD5Util.md5(text);
            txt_hash.setText(hash);
            lbl_status.setText("<html>Độ dài " + hash.length() + " ký tự HEX. "
                    + HistoryDao.tryInsertDigest("MD5", "TEXT", null, hash) + "</html>");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }
}
