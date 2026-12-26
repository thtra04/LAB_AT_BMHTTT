package week_05;

import java.awt.Color;
import java.awt.Dimension;
import java.awt.FlowLayout;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import java.nio.file.Path;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFileChooser;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JTextField;

/** Bài 5.3 - Form kiểm tra tính toàn vẹn tệp tin (SHA-256). */
public class frm_FileHash extends JFrame {

    private final JTextField txt_path = new JTextField();
    private final JButton btn_choose = new JButton("Choose File");
    private final JButton btn_hash = new JButton("File Hash");
    private final JButton btn_save = new JButton("Save Hash");
    private final JButton btn_verify = new JButton("Verify Hash");
    private final JTextField txt_hash = new JTextField();
    private final JLabel lbl_result = new JLabel("");
    private final JLabel lbl_status = new JLabel("Bấm Choose File để chọn tệp.");

    public frm_FileHash() {
        setTitle("File Hash - SHA-256 | Hoàng Thanh Trà - 1150080120 - 11CNPM2");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);

        btn_choose.addActionListener(e -> btn_chooseActionPerformed());
        btn_hash.addActionListener(e -> btn_hashActionPerformed());
        btn_save.addActionListener(e -> btn_saveActionPerformed());
        btn_verify.addActionListener(e -> btn_verifyActionPerformed());
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(16, 18, 16, 18));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.anchor = GridBagConstraints.WEST;

        JLabel title = new JLabel("KIỂM TRA TÍNH TOÀN VẸN TỆP (SHA-256)");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 3; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(title, g);

        g.gridwidth = 1; g.gridy = 1; g.gridx = 0; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        JLabel lFile = new JLabel("Tệp:");
        lFile.setPreferredSize(new Dimension(100, 22));
        root.add(lFile, g);

        txt_path.setPreferredSize(new Dimension(400, 28));
        g.gridx = 1; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(txt_path, g);

        btn_choose.setPreferredSize(new Dimension(115, 30));
        g.gridx = 2; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        root.add(btn_choose, g);

        JPanel btnRow = new JPanel(new FlowLayout(FlowLayout.LEFT, 8, 0));
        btn_hash.setPreferredSize(new Dimension(115, 30));
        btn_save.setPreferredSize(new Dimension(115, 30));
        btn_verify.setPreferredSize(new Dimension(125, 30));
        btnRow.add(btn_hash);
        btnRow.add(btn_save);
        btnRow.add(btn_verify);
        g.gridx = 1; g.gridy = 2; g.gridwidth = 2; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(btnRow, g);

        g.gridwidth = 1; g.gridy = 3; g.gridx = 0; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        root.add(new JLabel("SHA-256:"), g);

        txt_hash.setEditable(false);
        txt_hash.setFont(new Font("Monospaced", Font.PLAIN, 12));
        txt_hash.setPreferredSize(new Dimension(520, 28));
        g.gridx = 1; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(txt_hash, g);

        g.gridwidth = 1; g.gridy = 4; g.gridx = 0; g.weightx = 0; g.fill = GridBagConstraints.NONE;
        root.add(new JLabel("Kết quả:"), g);

        lbl_result.setFont(new Font("Segoe UI", Font.BOLD, 22));
        lbl_result.setPreferredSize(new Dimension(300, 41));
        g.gridx = 1; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_result, g);

        lbl_status.setPreferredSize(new Dimension(520, 38));
        g.gridx = 1; g.gridy = 5; g.gridwidth = 2; g.weightx = 1; g.fill = GridBagConstraints.HORIZONTAL;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    /** Tệp đang chọn; báo lỗi nếu ô đường dẫn trống. */
    private Path selectedFile() {
        if (txt_path.getText().isBlank()) {
            throw new IllegalStateException("Hãy bấm Choose File để chọn tệp.");
        }
        return Path.of(txt_path.getText().trim());
    }

    private void btn_chooseActionPerformed() {
        JFileChooser chooser = new JFileChooser();
        if (chooser.showOpenDialog(this) == JFileChooser.APPROVE_OPTION) {
            txt_path.setText(chooser.getSelectedFile().getAbsolutePath());
            txt_hash.setText("");
            lbl_result.setText("");
        }
    }

    private void btn_hashActionPerformed() {
        try {
            Path file = selectedFile();
            String hash = FileHashUtil.sha256(file);
            txt_hash.setText(hash);
            lbl_status.setText("<html>Đã băm tệp " + file.getFileName() + ". "
                    + HistoryDao.tryInsertDigest("SHA-256", "FILE", file.getFileName().toString(), hash) + "</html>");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void btn_saveActionPerformed() {
        try {
            Path side = FileHashUtil.saveHash(selectedFile());
            lbl_status.setText("<html>Đã lưu " + side + "</html>");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }

    private void btn_verifyActionPerformed() {
        try {
            boolean ok = FileHashUtil.verify(selectedFile());
            lbl_result.setText(ok ? "MATCH" : "MISMATCH");
            lbl_result.setForeground(ok ? new Color(0, 128, 0) : Color.RED);
            lbl_status.setText(ok
                    ? "Tệp KHÔNG bị thay đổi so với lúc Save Hash."
                    : "Tệp ĐÃ BỊ THAY ĐỔI so với lúc Save Hash!");
        } catch (Exception ex) {
            JOptionPane.showMessageDialog(this, ex.getMessage(), "Lỗi", JOptionPane.ERROR_MESSAGE);
        }
    }
}
