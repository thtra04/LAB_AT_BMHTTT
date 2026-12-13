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
import javax.swing.JPanel;
import javax.swing.SwingUtilities;
import javax.swing.UIManager;

/** Menu chinh cua LAB 2 - mo tung form con (Phan 3). */
public class frm_Menu extends JFrame {

    public frm_Menu() {
        setTitle("LAB 2 - Mã hóa đối xứng hiện đại");
        setDefaultCloseOperation(EXIT_ON_CLOSE);
        buildUI();
        pack();
        setLocationRelativeTo(null);
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(16, 18, 16, 18));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(6, 6, 6, 6);
        g.fill = GridBagConstraints.HORIZONTAL;

        JLabel title = new JLabel("LAB 2 - MÃ HÓA ĐỐI XỨNG HIỆN ĐẠI");
        title.setFont(new Font("Segoe UI", Font.BOLD, 20));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 2; g.weightx = 1;
        g.anchor = GridBagConstraints.WEST;
        root.add(title, g);

        JLabel hint = new JLabel("Chọn một bài để mở form tương ứng:");
        g.gridy = 1; root.add(hint, g);

        g.gridwidth = 1;
        addButton(root, g, 0, 2, "2.1 DES", () -> new frm_DES().setVisible(true));
        addButton(root, g, 1, 2, "2.2 TripleDES", () -> new frm_TripleDES().setVisible(true));
        addButton(root, g, 0, 3, "2.3 AES + Login", () -> new frm_AES().setVisible(true));
        addButton(root, g, 1, 3, "2.4 RC4", () -> new frm_RC4().setVisible(true));
        addButton(root, g, 0, 4, "2.5 Twofish", () -> new frm_Twofish().setVisible(true));
        addButton(root, g, 1, 4, "2.6 Nâng cao - AES-CTR", () -> new frm_AES_CTR().setVisible(true));
        addButton(root, g, 0, 5, "Kết nối SQL Server", () -> new frm_KetNoiSQL().setVisible(true));
        addButton(root, g, 1, 5, "Xem lịch sử", () -> new frm_LichSu().setVisible(true));

        JLabel foot = new JLabel("Bài nâng cao 02 (AES-CBC) viết bằng Python: chạy tệp aes_cbc_gui.py.");
        g.gridx = 0; g.gridy = 6; g.gridwidth = 2; g.weightx = 1;
        root.add(foot, g);

        setContentPane(root);
    }

    private void addButton(JPanel root, GridBagConstraints g, int x, int y, String text, Runnable action) {
        JButton b = new JButton(text);
        b.setPreferredSize(new Dimension(230, 32));
        b.addActionListener(e -> action.run());
        g.gridx = x; g.gridy = y; g.gridwidth = 1; g.weightx = 0;
        root.add(b, g);
    }

    public static void main(String[] args) {
        try {
            UIManager.setLookAndFeel(UIManager.getSystemLookAndFeelClassName());
        } catch (Exception ignored) {
        }
        SwingUtilities.invokeLater(() -> new frm_Menu().setVisible(true));
    }
}
