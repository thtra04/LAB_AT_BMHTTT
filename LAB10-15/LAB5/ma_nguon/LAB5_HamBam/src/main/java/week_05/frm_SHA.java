package week_05;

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

/** Bài 5.2 - Form các hàm băm họ SHA (SHA-1, SHA-256, SHA-512). */
public class frm_SHA extends JFrame {

    private final JTextArea txt_plaintext = new JTextArea(2, 42);
    private final JButton btn_sha = new JButton("SHA Hash");
    private final JTextArea txt_sha1 = new JTextArea(1, 42);
    private final JTextArea txt_sha256 = new JTextArea(2, 42);
    private final JTextArea txt_sha512 = new JTextArea(3, 42);
    private final JLabel lbl_status = new JLabel("Nhập văn bản rồi bấm SHA Hash.");

    public frm_SHA() {
        setTitle("SHA Hash | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_sha.addActionListener(e -> btn_shaActionPerformed());
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(16, 18, 16, 18));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.anchor = GridBagConstraints.NORTHWEST;

        JLabel title = new JLabel("HỌ HÀM BĂM SHA (SHA-1, SHA-256, SHA-512)");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(title, g);

        g.gridwidth = 1;
        addAreaRow(root, g, 1, "Plaintext:", txt_plaintext, true, 520, 60, false);

        btn_sha.setPreferredSize(new Dimension(130, 30));
        g.gridx = 1; g.gridy = 2; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        root.add(btn_sha, g);

        addAreaRow(root, g, 3, "SHA-1:", txt_sha1, false, 520, 42, true);
        addAreaRow(root, g, 4, "SHA-256:", txt_sha256, false, 520, 46, true);
        addAreaRow(root, g, 5, "SHA-512:", txt_sha512, false, 520, 68, true);

        lbl_status.setPreferredSize(new Dimension(520, 38));
        g.gridx = 1; g.gridy = 6; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private void addAreaRow(JPanel root, GridBagConstraints g, int row, String label,
            JTextArea area, boolean editable, int w, int h, boolean mono) {
        g.gridx = 0; g.gridy = row; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        JLabel l = new JLabel(label);
        l.setPreferredSize(new Dimension(100, 22));
        root.add(l, g);

        area.setLineWrap(true);
        area.setEditable(editable);
        if (mono) {
            area.setFont(new Font("Monospaced", Font.PLAIN, 12));
        }
        JScrollPane sp = new JScrollPane(area);
        sp.setPreferredSize(new Dimension(w, h));
        g.gridx = 1; g.weightx = 1; g.fill = GridBagConstraints.BOTH;
        root.add(sp, g);
    }

    private void btn_shaActionPerformed() {
        String text = txt_plaintext.getText();
        try {
            txt_sha1.setText(SHAUtil.sha1(text));
            txt_sha256.setText(SHAUtil.sha256(text));
            txt_sha512.setText(SHAUtil.sha512(text));
            HistoryDao.tryInsertDigest("SHA-1", "TEXT", null, txt_sha1.getText());
            HistoryDao.tryInsertDigest("SHA-512", "TEXT", null, txt_sha512.getText());
            lbl_status.setText("<html>Độ dài: 40 / 64 / 128 ký tự HEX. "
                    + HistoryDao.tryInsertDigest("SHA-256", "TEXT", null, txt_sha256.getText()) + "</html>");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }
}
