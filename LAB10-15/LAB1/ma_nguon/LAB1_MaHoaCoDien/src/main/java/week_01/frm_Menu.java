package week_01;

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

/** Menu chính của LAB 1 - mở từng form con. */
public class frm_Menu extends JFrame {

    public frm_Menu() {
        setTitle("LAB 1 - Mã hóa đối xứng cổ điển");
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

        JLabel title = new JLabel("LAB 1 - MÃ HÓA ĐỐI XỨNG CỔ ĐIỂN");
        title.setFont(new Font("Segoe UI", Font.BOLD, 20));
        g.gridx = 0; g.gridy = 0; g.gridwidth = 3; g.weightx = 1;
        g.anchor = GridBagConstraints.WEST;
        root.add(title, g);

        JLabel hint = new JLabel("Chọn một bài để mở form tương ứng:");
        g.gridy = 1; root.add(hint, g);

        g.gridwidth = 1;
        addButton(root, g, 0, 2, "1.1 Caesar", () -> new frm_Caesar().setVisible(true));
        addButton(root, g, 1, 2, "1.2 Vigenère", () -> new frm_Vigenere().setVisible(true));
        addButton(root, g, 2, 2, "1.3 Rail Fence", () -> new frm_RailFence().setVisible(true));
        addButton(root, g, 0, 3, "1.4 Playfair", () -> new frm_Playfair().setVisible(true));
        addButton(root, g, 1, 3, "1.5 Transposition", () -> new frm_Transposition().setVisible(true));
        addButton(root, g, 2, 3, "1.6 Autokey", () -> new frm_Autokey().setVisible(true));
        addButton(root, g, 0, 4, "Nâng cao 01 - Tổng hợp", () -> new frm_TongHop().setVisible(true));
        addButton(root, g, 1, 4, "Nâng cao 02 - Tấn công", () -> new frm_TanCong().setVisible(true));
        addButton(root, g, 2, 4, "Kết nối SQL Server", () -> new frm_KetNoiSQL().setVisible(true));

        JLabel foot = new JLabel("Mỗi form mở ra là một cửa sổ riêng; đóng form con không làm tắt chương trình.");
        g.gridx = 0; g.gridy = 5; g.gridwidth = 3; g.weightx = 1;
        root.add(foot, g);

        setContentPane(root);
    }

    private void addButton(JPanel root, GridBagConstraints g, int x, int y, String text, Runnable action) {
        JButton b = new JButton(text);
        b.setPreferredSize(new Dimension(210, 32));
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
